from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversionRequest(BaseModel):
    from_currency: str = Field(..., min_length=3, max_length=3, examples=["USD"])
    to_currency: str = Field(..., min_length=3, max_length=3, examples=["EUR"])
    amount: float = Field(..., gt=0)


class ConversionResponse(BaseModel):
    from_currency: str
    to_currency: str
    amount: float
    rate: float
    converted_amount: float


class ConversionHistoryItem(ConversionResponse):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
