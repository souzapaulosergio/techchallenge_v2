from sklearn.preprocessing import RobustScaler
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.regularizers import l2
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.losses import Huber
from tensorflow.keras.layers import (
    LSTM,
    Dense,
    Dropout,
    BatchNormalization
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    mean_absolute_percentage_error
)

from tensorflow.keras.callbacks import (
    EarlyStopping,
    ReduceLROnPlateau
)

from app.infraestructure.monitoring.metrics import (
# treino
LAST_TRAIN_LOSS,
LAST_VAL_LOSS,
LAST_TRAIN_MAE,
LAST_VAL_MAE,
TEST_MAE,
TEST_RMSE,
TEST_MAPE,
DIRECIONAL_ACCURACY,
DAY_MAE,
DAY_RMSE,
DAY_MAPE
)

import mlflow
import mlflow.tensorflow
import numpy as np
import pandas as pd
import os
import joblib


class LSTMModel:

    def __init__(self, symbol):
        self.symbol = symbol.replace(".SA", "")
        self.model = None
        self.scaler = RobustScaler()

        self.look_back = 40
        self.forecast_days = 5

        self.base_path = "models"
        self.symbol_path = os.path.join(
            self.base_path,
            self.symbol
        )

        os.makedirs(
            self.symbol_path,
            exist_ok=True
        )

        self.model_path = os.path.join(
            self.symbol_path,
            "model.keras"
        )

        self.scaler_path = os.path.join(
            self.symbol_path,
            "scaler.pkl"
        )

        self.features = [
            "log_price",
            "volume",
            "daily_return",
            "log_return",
            "volatility_5",
            "volatility_20",
            "rsi",
            "macd",
            "macd_signal",
            "trend_5",
            "trend_20",
            "trend_50",
            "momentum_1",
            "momentum_3",
            "momentum_5",
            "momentum_10",
            "volume_ratio",
            "bollinger_position",
            "high_low_spread"
        ]

    def save_artifacts(self):
        if self.model:
            self.model.save(self.model_path)
        joblib.dump(self.scaler, self.scaler_path)

    def load_artifacts(self):
        if not os.path.exists(self.model_path):
            raise Exception(f"Modelo não encontrado para {self.symbol}")
        self.model = load_model(self.model_path)
        self.scaler = joblib.load(self.scaler_path)

    def validate_features(self, df):
        required_columns = ["price"]
        optional_columns = ["volume", "high", "low"]

        # Conversão de nomes para minúsculas se vierem do Yahoo Finance/Banco
        df.columns = [c.lower() for c in df.columns]
        
        # Mapeamento para garantir "price"
        if "price" not in df.columns and "close" in df.columns:
            df["price"] = df["close"]

        for column in required_columns:
            if column not in df.columns:
                raise Exception(f"Coluna obrigatória ausente: {column}")

        for column in optional_columns:
            if column not in df.columns:
                df[column] = df["price"] if column != "volume" else 0

        return df

    def calculate_rsi(self, series, period=14):
        delta = series.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        # Usando EMA/SMMA para o RSI ficar mais estável
        avg_gain = gain.ewm(com=period - 1, adjust=False).mean()
        avg_loss = loss.ewm(com=period - 1, adjust=False).mean()

        rs = avg_gain / (avg_loss + 1e-9)
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def add_features(self, df, training=True):
        df = self.validate_features(df)
        df = df.copy()

        df["sma_20"] = df["price"].rolling(20).mean()
        df["ema_12"] = df["price"].ewm(span=12, adjust=False).mean()
        df["ema_26"] = df["price"].ewm(span=26, adjust=False).mean()

        df["daily_return"] = df["price"].pct_change()
        df["volatility"] = df["daily_return"].rolling(20).std()
        df["rsi"] = self.calculate_rsi(df["price"]) / 100.0
        df["macd"] = (df["ema_12"] - df["ema_26"]) / df["price"]

        df["trend_20"] = df["price"] / df["sma_20"]
        df["momentum_5"] = df["price"].pct_change(5)
        df["log_return"] = np.log(df["price"] / df["price"].shift(1))

        df["volatility_5"] = df["daily_return"].rolling(5).std()
        df["volatility_20"] = df["daily_return"].rolling(20).std()

        df["trend_5"] = df["price"] / df["price"].rolling(5).mean()
        df["trend_50"] = df["price"] / df["price"].rolling(50).mean()

        df["momentum_1"] = df["price"].pct_change(1)
        df["momentum_3"] = df["price"].pct_change(3)
        df["momentum_10"] = df["price"].pct_change(10)

        df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()
        df["volume_ratio"] = df["volume"] / (df["volume"].rolling(20).mean() + 1e-9)

        rolling_std = df["price"].rolling(20).std()
        upper = df["sma_20"] + rolling_std * 2
        lower = df["sma_20"] - rolling_std * 2
        df["bollinger_position"] = (df["price"] - lower) / (upper - lower + 1e-9)
        df["high_low_spread"] = (df["high"] - df["low"]) / df["price"]
        df["log_price"] = np.log(df["price"])

        if training:
            for d in range(1, self.forecast_days + 1):
                # Usando o retorno percentual futuro de cada período individual subsequente
                df[f"target_{d}"] = df["price"].pct_change(d).shift(-d)
                # Clipagem estatística para evitar perturbações por outliers em cada dia do target
                df[f"target_{d}"] = np.clip(df[f"target_{d}"], -0.15, 0.15)

        df = df.replace([np.inf, -np.inf], np.nan)
        df = df.dropna()
        return df

    def prepare_data(self, df, fit_scaler=False):
        data = df[self.features].astype(np.float32).values

        if fit_scaler:
            scaled_data = self.scaler.fit_transform(data)
        else:
            scaled_data = self.scaler.transform(data)

        X = []
        y = []

        target_columns = [f"target_{d}" for d in range(1, self.forecast_days + 1)]

        for i in range(len(scaled_data) - self.look_back):
            X.append(scaled_data[i : i + self.look_back])
            
            target_values = (
                df.iloc[i + self.look_back][target_columns]
                .astype(np.float32)
                .to_numpy()
            )
            y.append(target_values)

        X = np.array(X, dtype=np.float32)
        y = np.array(y, dtype=np.float32)

        print("X dtype:", X.dtype, X.shape)
        print("y dtype:", y.dtype, y.shape)

        return X, y

    def build_model(self, input_shape):
        model = Sequential([
            LSTM(
                128,
                return_sequences=True,
                input_shape=input_shape
            ),
            Dropout(0.3),
            BatchNormalization(),
            
            LSTM(64, return_sequences=True),
            Dropout(0.3),
            
            LSTM(32, return_sequences=False),
            Dropout(0.2),
            
            Dense(64, activation="relu"),
            Dropout(0.2),
            
            # CORREÇÃO: Camada final de saída dimensionada para produzir a previsão de n_days à frente
            Dense(self.forecast_days, activation="linear")
        ])

        # Learning rate saudável com decaimento exponencial gerenciável para regressão multi-target
        optimizer = Adam(learning_rate=0.0005, clipnorm=1.0)

        model.compile(
            optimizer=optimizer,
            loss=Huber(delta=0.01),  # Huber ideal para volatilidade mitigada de regressão
            metrics=["mae"]
        )

        return model

    def train(self, df):

        df = self.add_features(df, training=True)

        split_index = int(len(df) * 0.9)
        train_df = df.iloc[:split_index]
        test_df = df.iloc[split_index - self.look_back:]

        X_train, y_train = self.prepare_data(
            train_df,
            fit_scaler=True
        )

        X_test, y_test = self.prepare_data(
            test_df,
            fit_scaler=False
        )

        self.model = self.build_model(
            input_shape=(
                X_train.shape[1],
                X_train.shape[2]
            )
        )

        early_stop = EarlyStopping(
            monitor="val_loss",
            patience=10,
            restore_best_weights=True
        )

        reduce_lr = ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.3,
            patience=3,
            min_lr=1e-6
        )

        try:
            # evita erro de run ativa
            if mlflow.active_run():
                mlflow.end_run()

            with mlflow.start_run(run_name=self.symbol):

                mlflow.log_params({
                    "look_back": self.look_back,
                    "forecast_days": self.forecast_days,
                    "features_count": len(self.features)
                })

                history = self.model.fit(
                    X_train,
                    y_train,
                    validation_data=(X_test, y_test),
                    epochs=40,
                    batch_size=32,
                    shuffle=False,
                    callbacks=[early_stop, reduce_lr],
                    verbose=1
                )

                # métricas finais
                loss = float(history.history["loss"][-1])
                val_loss = float(history.history["val_loss"][-1])

                mae = float(history.history["mae"][-1]) \
                    if "mae" in history.history else 0.0

                val_mae = float(history.history["val_mae"][-1]) \
                    if "val_mae" in history.history else 0.0

                # avaliação direcional
                direction_acc = self.evaluate_direction(
                                                            X_test,
                                                            y_test
                                                        )
                
                eval_metrics = self.evaluate_metrics(
                                                        X_test,
                                                        y_test
                                                    )

                                # ===== MLFLOW =====
                mlflow.log_metric("loss", loss)
                mlflow.log_metric("val_loss", val_loss)

                mlflow.log_metric(
                    "mean_directional_accuracy",
                    direction_acc
                )

                # métricas reais de validação
                mlflow.log_metric(
                    "test_mae",
                    eval_metrics["global"]["mae"]
                )

                mlflow.log_metric(
                    "test_rmse",
                    eval_metrics["global"]["rmse"]
                )

                mlflow.log_metric(
                    "test_mape",
                    eval_metrics["global"]["mape"]
                )

                # métricas por horizonte
                for day, values in eval_metrics["per_day"].items():

                    metric_prefix = day.replace("+", "_")

                    mlflow.log_metric(
                        f"{metric_prefix}_mae",
                        values["mae"]
                    )

                    mlflow.log_metric(
                        f"{metric_prefix}_rmse",
                        values["rmse"]
                    )

                    mlflow.log_metric(
                        f"{metric_prefix}_mape",
                        values["mape"]
                    )

                mlflow.tensorflow.log_model(
                    self.model,
                    artifact_path="model"
                )

                # treino
                LAST_TRAIN_LOSS.set(loss)
                LAST_VAL_LOSS.set(val_loss)

                LAST_TRAIN_MAE.set(mae)
                LAST_VAL_MAE.set(val_mae)

                # métricas reais de validação
                TEST_MAE.set(
                    eval_metrics["global"]["mae"]
                )

                TEST_RMSE.set(
                    eval_metrics["global"]["rmse"]
                )

                TEST_MAPE.set(
                    eval_metrics["global"]["mape"]
                )

                # accuracy direcional
                DIRECIONAL_ACCURACY.set(
                    direction_acc
                )

                # D+1 -> D+5
                for i in range(1, self.forecast_days + 1):

                    metrics_day = eval_metrics["per_day"][f"D+{i}"]

                    DAY_MAE[i].set(
                        metrics_day["mae"]
                    )

                    DAY_RMSE[i].set(
                        metrics_day["rmse"]
                    )

                    DAY_MAPE[i].set(
                        metrics_day["mape"]
                    )

            self.save_artifacts()

            return {
                    "loss": loss,
                    "val_loss": val_loss,
                    "mae": mae,
                    "val_mae": val_mae,
                    "directional_accuracy": direction_acc,
                    "evaluation_metrics": eval_metrics
                }

        finally:
            # garante limpeza mesmo em erro
            if mlflow.active_run():
                mlflow.end_run()
                
    def predict(self, df):
        self.load_artifacts()

        df = self.add_features(df, training=False)

        data = (
            df[self.features]
            .astype(np.float32)
            .values
        )

        data_scaled = self.scaler.transform(data)
        last_sequence = data_scaled[-self.look_back:]

        # Executa a inferência direta (retorna um array contendo os 5 retornos estimados)
        pred = self.model.predict(
            last_sequence.reshape(1, self.look_back, len(self.features)),
            verbose=0
        )[0]

        last_price = float(df["price"].iloc[-1])
        predictions = {}

        # CORREÇÃO: Aplica a taxa de retorno acumulada/composta sobre o último preço observado
        # para mapear os 5 dias subsequentes de forma limpa e estruturada
        current_price = last_price
        for i, future_return in enumerate(pred):
            # Limita possíveis variações brutas incoerentes
            future_return = float(np.clip(future_return, -0.12, 0.12))
            
            # Seus targets são retornos agregados acumulados a partir do dia atual (pct_change(d))
            # d_price = last_price * (1 + return_d)
            target_price = last_price * (1.0 + future_return)

            predictions[f"D+{i+1}"] = {
                "return": round(future_return * 100, 2),
                "price": round(target_price, 2)
            }

        return predictions

    def evaluate_direction(self, X_test, y_test):
        pred = self.model.predict(X_test, verbose=0)

        # Captura as direções implícitas (alta +1, baixa -1, estável 0)
        pre_direction = np.sign(pred)
        real_direction = np.sign(y_test)

        accuracy = np.mean(pre_direction == real_direction)
        print(f"Mean Directional Accuracy (D+1 to D+5): {accuracy:.2%}")
        return float(accuracy)
    
    def evaluate_metrics(self, X_test, y_test):
        pred = self.model.predict(X_test, verbose=0)

        metrics = {}

        # ===== MÉTRICAS GLOBAIS =====
        mae = mean_absolute_error(
            y_test.flatten(),
            pred.flatten()
        )

        rmse = np.sqrt(
            mean_squared_error(
                y_test.flatten(),
                pred.flatten()
            )
        )

        # evita divisão por zero no MAPE
        epsilon = 1e-8

        mape = np.mean(
            np.abs(
                (y_test.flatten() - pred.flatten())
                / (np.abs(y_test.flatten()) + epsilon)
            )
        ) * 100

        metrics["global"] = {
            "mae": float(mae),
            "rmse": float(rmse),
            "mape": float(mape)
        }

        # ===== MÉTRICAS POR HORIZONTE =====
        per_day = {}

        for i in range(self.forecast_days):
            y_true = y_test[:, i]
            y_pred = pred[:, i]

            mae_day = mean_absolute_error(
                y_true,
                y_pred
            )

            rmse_day = np.sqrt(
                mean_squared_error(
                    y_true,
                    y_pred
                )
            )

            mape_day = np.mean(
                np.abs(
                    (y_true - y_pred)
                    / (np.abs(y_true) + epsilon)
                )
            ) * 100

            per_day[f"D+{i+1}"] = {
                "mae": float(mae_day),
                "rmse": float(rmse_day),
                "mape": float(mape_day)
            }

        metrics["per_day"] = per_day

        return metrics