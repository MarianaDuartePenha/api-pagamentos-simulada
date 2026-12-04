from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.pagamento import Pagamento
from app.schemas.pagamento import PagamentoCreate, PagamentoOut, AcaoPagamento
from app.services.pagamento_service import obter, aplicar_transicao

router = APIRouter(prefix="/pagamentos", tags=["pagamentos"])


@router.post("", response_model=PagamentoOut, status_code=201)
def criar(
    payload: PagamentoCreate,
    db: Session = Depends(get_db),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    if idempotency_key:
        existente = db.query(Pagamento).filter(Pagamento.idempotency_key == idempotency_key).first()
        if existente:
            return existente

    pagamento = Pagamento(**payload.model_dump(), idempotency_key=idempotency_key, status="CRIADO")
    db.add(pagamento)
    db.commit()
    db.refresh(pagamento)
    return pagamento


@router.get("", response_model=list[PagamentoOut])
def listar(status: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Pagamento)
    if status:
        q = q.filter(Pagamento.status == status.upper())
    return q.order_by(Pagamento.criado_em.desc()).all()


@router.get("/{pagamento_id}", response_model=PagamentoOut)
def buscar(pagamento_id: str, db: Session = Depends(get_db)):
    return obter(db, pagamento_id)


@router.post("/{pagamento_id}/autorizar", response_model=PagamentoOut)
def autorizar(pagamento_id: str, _: AcaoPagamento | None = None, db: Session = Depends(get_db)):
    return aplicar_transicao(db, pagamento_id, "autorizar")


@router.post("/{pagamento_id}/capturar", response_model=PagamentoOut)
def capturar(pagamento_id: str, _: AcaoPagamento | None = None, db: Session = Depends(get_db)):
    return aplicar_transicao(db, pagamento_id, "capturar")


@router.post("/{pagamento_id}/cancelar", response_model=PagamentoOut)
def cancelar(pagamento_id: str, _: AcaoPagamento | None = None, db: Session = Depends(get_db)):
    return aplicar_transicao(db, pagamento_id, "cancelar")


@router.post("/{pagamento_id}/estornar", response_model=PagamentoOut)
def estornar(pagamento_id: str, _: AcaoPagamento | None = None, db: Session = Depends(get_db)):
    return aplicar_transicao(db, pagamento_id, "estornar")
