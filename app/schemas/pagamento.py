from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class PagamentoCreate(BaseModel):
    valor: float = Field(gt=0)
    moeda: str = Field(default="BRL", min_length=3, max_length=3)
    metodo: str = Field(pattern="^(cartao|pix|boleto)$")
    cliente_email: str = Field(min_length=5, max_length=120)
    referencia_externa: str | None = Field(default=None, max_length=80)


class PagamentoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    valor: float
    moeda: str
    metodo: str
    status: str
    referencia_externa: str | None
    idempotency_key: str | None
    cliente_email: str
    criado_em: datetime
    atualizado_em: datetime


class AcaoPagamento(BaseModel):
    motivo: str | None = Field(default=None, max_length=200)
