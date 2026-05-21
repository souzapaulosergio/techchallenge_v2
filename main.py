from  fastapi import FastAPI
from fastapi.responses import JSONResponse
from app.api.routes.ticker_routes import router as ticker_router
from app.core.database import Base, engine, SessionLocal
from fastapi.responses import Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(
    title="B3 Ticker API",
    description="API para obter e armazenar dados históricos de ações da B3 usando yfinance",
    version="1.0.0"
)

Base.metadata.create_all(bind=SessionLocal().get_bind()) 
app.include_router(ticker_router)

@app.get("/")
async def root():
    return JSONResponse(
        content = {
            "Message" : "Bem vindo ao Book to Scrape",
            "version": "1.0.0",
            "docs": "/docs"
        }
    )

@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )