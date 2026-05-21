import yfinance as yf
from datetime import datetime, timedelta

class YFinanceClient:
    
    def get_ticker_info(self, symbol: str):
        ticker = yf.Ticker(symbol)

        today = datetime.today().date()

        yesterday = today - timedelta(days=0)

        start_date = yesterday - timedelta(days=5000)

        hist = ticker.history(start=start_date, end=yesterday)

        print(yesterday)

        if hist.empty:
            return None
        
        result = []

        for index, row in hist.iterrows():
            result.append({
            "symbol": symbol,
            "price": float(row["Close"]),
            "open": float(row["Open"]),
            "high": float(row["High"]),
            "low": float(row["Low"]),
            "volume": int(row["Volume"]),
            "date": str(row.name.date())
        })
        return result