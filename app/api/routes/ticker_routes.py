from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.application.service.b3_service import B3Service

from app.infraestructure.monitoring.metrics import (
    REQUEST_COUNT,
    REQUEST_LATENCY,
    TRAIN_COUNTER,
    PREDICT_COUNTER,
    LAST_TRAIN_LOSS,
    LAST_TRAIN_MAE
)

router = APIRouter(prefix="/tickers", tags=["tickers"])

service = B3Service()


@router.get("/{symbol}/history",
            operation_id="getstockerhistory",
            summary="Obter dados historicos de uma ação",
            description="Retorna dados historicos de uma ação para um determinado ativo"
            )
def get_history(symbol: str, db: Session = Depends(get_db)):
    REQUEST_COUNT.labels("GET", "/history").inc()

    with REQUEST_LATENCY.labels("/history").time():
        return service.get_and_save_history(
            db,
            symbol.upper()
        )


@router.get("/{symbol}/predict",
            operation_id="predictstockprice",
            summary="Prever direção do preço de uma ação",
            description="Prever a direção de uma ação para um determinado ativo"
            )
def predict(symbol: str, db: Session = Depends(get_db)):
    REQUEST_COUNT.labels("GET", "/predict").inc()

    with REQUEST_LATENCY.labels("/predict").time():
        PREDICT_COUNTER.inc()

        return service.predict_price(
            db,
            symbol.upper()
        )


@router.post("/{symbol}/train",
             operation_id="trainstocker",
             summary="Treinar modelo de previsão de preço de uma ação",
             description="Treina o modelo de previsão de preço para um determinado ativo"
             )
def train(symbol: str, db: Session = Depends(get_db)):
    REQUEST_COUNT.labels("POST", "/train").inc()

    with REQUEST_LATENCY.labels("/train").time():

        result = service.train_model(
            db,
            symbol.upper()
        )

        TRAIN_COUNTER.inc()

        if "loss" in result:
            LAST_TRAIN_LOSS.set(result["loss"])

        if "mae" in result:
            LAST_TRAIN_MAE.set(result["mae"])

        return result