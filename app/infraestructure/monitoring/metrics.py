from prometheus_client import (
    Counter,
    Histogram,
    Gauge
)

from prometheus_client import (
    Counter,
    Gauge,
    Histogram
)

# =====================================================
# FASTAPI
# =====================================================

REQUEST_COUNT = Counter(
    "fastapi_requests_total",
    "Total requests",
    ["method", "endpoint"]
)

REQUEST_LATENCY = Histogram(
    "fastapi_request_duration_seconds",
    "Request latency",
    ["endpoint"]
)

# Tempo de treinamento
TRAIN_DURATION = Histogram(
    "model_train_duration_seconds",
    "Training duration"
)

# Tempo de inferência
PREDICT_DURATION = Histogram(
    "model_predict_duration_seconds",
    "Prediction duration"
)

# =====================================================
# MODELO ML
# =====================================================

TRAIN_COUNTER = Counter(
    "model_training_total",
    "Total model trainings"
)

PREDICT_COUNTER = Counter(
    "model_predictions_total",
    "Total predictions"
)

# =====================================================
# TREINAMENTO
# =====================================================

LAST_TRAIN_LOSS = Gauge(
    "model_last_loss",
    "Last training loss"
)

LAST_VAL_LOSS = Gauge(
    "model_val_loss",
    "Last validation loss"
)

LAST_TRAIN_MAE = Gauge(
    "model_last_mae",
    "Last training MAE"
)

LAST_VAL_MAE = Gauge(
    "model_val_mae",
    "Last validation MAE"
)

# =====================================================
# VALIDAÇÃO REAL
# =====================================================

TEST_MAE = Gauge(
    "model_test_mae",
    "Validation MAE"
)

TEST_RMSE = Gauge(
    "model_test_rmse",
    "Validation RMSE"
)

TEST_MAPE = Gauge(
    "model_test_mape",
    "Validation MAPE"
)

DIRECIONAL_ACCURACY = Gauge(
    "model_direcional_accuracy",
    "Directional accuracy"
)

# =====================================================
# PREVISÃO POR HORIZONTE (D+1 -> D+5)
# =====================================================

DAY_MAE = {
    i: Gauge(
        f"model_day_{i}_mae",
        f"MAE D+{i}"
    )
    for i in range(1, 6)
}

DAY_RMSE = {
    i: Gauge(
        f"model_day_{i}_rmse",
        f"RMSE D+{i}"
    )
    for i in range(1, 6)
}

DAY_MAPE = {
    i: Gauge(
        f"model_day_{i}_mape",
        f"MAPE D+{i}"
    )
    for i in range(1, 6)
}

# =====================================================
# ERRO ONLINE / DRIFT
# =====================================================

MODEL_PREDICTION_ERROR = Histogram(
    "model_prediction_error",
    "Prediction error distribution"
)