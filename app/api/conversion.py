from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.conversion import ConversionHistory
from app.schemas.conversion import ConversionHistoryItem, ConversionRequest, ConversionResponse
from app.services.exchange import ExchangeRateError, get_rate

router = APIRouter()


@router.post("/convert", response_model=ConversionResponse)
def convert_currency(payload: ConversionRequest, db: Session = Depends(get_db)):
    try:
        rate = get_rate(payload.from_currency, payload.to_currency)
    except ExchangeRateError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    from_currency = payload.from_currency.upper()
    to_currency = payload.to_currency.upper()
    converted_amount = payload.amount * rate

    record = ConversionHistory(
        from_currency=from_currency,
        to_currency=to_currency,
        amount=payload.amount,
        rate=rate,
        converted_amount=converted_amount,
    )
    db.add(record)
    db.commit()

    return ConversionResponse(
        from_currency=from_currency,
        to_currency=to_currency,
        amount=payload.amount,
        rate=rate,
        converted_amount=converted_amount,
    )


@router.get("/history", response_model=list[ConversionHistoryItem])
def get_history(limit: int = 20, db: Session = Depends(get_db)):
    return (
        db.query(ConversionHistory)
        .order_by(ConversionHistory.created_at.desc())
        .limit(limit)
        .all()
    )
