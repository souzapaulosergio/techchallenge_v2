import pandas as pd
from app.infraestructure.external.yfinance_client import YFinanceClient
from app.infraestructure.repositories.b3_repository import B3Repository
from app.infraestructure.ml.lstm_model import LSTMModel

class B3Service:

    def __init__(self) -> None:
        self.client = YFinanceClient()
        self.repo = B3Repository()

    def get_and_save_history(self, db, symbol: str):
        if not symbol.endswith(".SA"):
            symbol = f"{symbol}.SA"

        data = self.client.get_ticker_info(symbol)

        if not data:
            raise Exception("Ticker não encontrado")
        
        self.repo.save_bach(db, data)
        
        return data

    def predict_price(self, db, symbol: str):

        if not symbol.endswith(".SA"):

            symbol = f"{symbol}.SA"

        data = self.repo.get_history(
            db,
            symbol
        )

        df = pd.DataFrame([
            {
                "date": d.date,
                "price": d.price,
                "volume": d.volume,
                "high": d.high,
                "low": d.low,
                "open": d.open
            }
            for d in data
        ])

        df = df.sort_values("date")

        model = LSTMModel(symbol)

        predictions = model.predict(df)

        return {
            "symbol": symbol,
            "predictions": predictions
        }
    
    def train_model(self, db, symbol: str):
        if not symbol.endswith(".SA"):

            symbol = f"{symbol}.SA"

        data = self.repo.get_history(
            db,
            symbol
        )

        df = pd.DataFrame([
                            {
                                "date": d.date,
                                "price": d.price,
                                "volume": d.volume,
                                "high": d.high,
                                "low": d.low,
                                "open": d.open
                            }
                            for d in data
                        ])

        df = df.sort_values(
            "date",
            ascending=True
            ).reset_index(
                drop=True
            )

        model = LSTMModel(symbol)

        model.train(df)
        return {
            "message": f"Modelo treinado para {symbol}"
        }