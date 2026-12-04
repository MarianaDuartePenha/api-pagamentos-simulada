from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.pagamento import Pagamento

TRANSICOES = {
    "autorizar": {"de": {"CRIADO"}, "para": "AUTORIZADO"},
    "capturar":  {"de": {"AUTORIZADO"}, "para": "CAPTURADO"},
    "cancelar":  {"de": {"CRIADO", "AUTORIZADO"}, "para": "CANCELADO"},
    "estornar":  {"de": {"CAPTURADO"}, "para": "ESTORNADO"},
}


def obter(db: Session, pagamento_id: str) -> Pagamento:
    pagamento = db.get(Pagamento, pagamento_id)
    if not pagamento:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    return pagamento


def aplicar_transicao(db: Session, pagamento_id: str, acao: str) -> Pagamento:
    regra = TRANSICOES[acao]
    pagamento = obter(db, pagamento_id)
    if pagamento.status not in regra["de"]:
        raise HTTPException(
            status_code=409,
            detail=f"Não é possível '{acao}' pagamento com status '{pagamento.status}'",
        )
    pagamento.status = regra["para"]
    db.commit()
    db.refresh(pagamento)
    return pagamento
