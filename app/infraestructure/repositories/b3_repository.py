from sqlalchemy.orm import Session
from app.infraestructure.database.models.ticket_model import TickerModel

class B3Repository:
    
    from sqlalchemy.orm import Session
from app.infraestructure.database.models.ticket_model import TickerModel
from sqlalchemy import tuple_

class B3Repository:

    def save_bach(self, db: Session, data_list: list):

        if not data_list:
            return

        # ==========================================
        # MONTA CHAVES (symbol, date)
        # ==========================================
        keys = [
            (data["symbol"], data["date"])
            for data in data_list
        ]

        # ==========================================
        # BUSCA REGISTROS EXISTENTES
        # ==========================================
        existing = db.query(
            TickerModel.symbol,
            TickerModel.date
        ).filter(
            tuple_(
                TickerModel.symbol,
                TickerModel.date
            ).in_(keys)
        ).all()

        # ==========================================
        # CONVERTE PARA SET
        # ==========================================
        existing_set = {
            (row.symbol, row.date)
            for row in existing
        }

        # ==========================================
        # FILTRA SOMENTE NOVOS
        # ==========================================
        new_records = [
            TickerModel(**data)
            for data in data_list
            if (data["symbol"], data["date"]) not in existing_set
        ]

        # ==========================================
        # INSERT EM LOTE
        # ==========================================
        if new_records:

            db.bulk_save_objects(new_records)

            db.commit()
    
    def list_all(self, db: Session):
        return db.query(TickerModel).all()
    
    def get_history(self, db, symbol: str):
        return db.query(TickerModel)\
        .filter(TickerModel.symbol == symbol)\
        .order_by(TickerModel.date)\
        .all()