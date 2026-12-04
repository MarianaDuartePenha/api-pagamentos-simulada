import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Testing = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override():
        db = Testing()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


PAYLOAD = {"valor": 150.0, "moeda": "BRL", "metodo": "cartao", "cliente_email": "ana@exemplo.com"}


def criar(client, key=None):
    headers = {"Idempotency-Key": key} if key else {}
    r = client.post("/pagamentos", json=PAYLOAD, headers=headers)
    assert r.status_code == 201
    return r.json()


def test_fluxo_captura(client):
    p = criar(client)
    assert p["status"] == "CRIADO"

    r = client.post(f"/pagamentos/{p['id']}/autorizar")
    assert r.status_code == 200
    assert r.json()["status"] == "AUTORIZADO"

    r = client.post(f"/pagamentos/{p['id']}/capturar")
    assert r.status_code == 200
    assert r.json()["status"] == "CAPTURADO"

    r = client.post(f"/pagamentos/{p['id']}/estornar")
    assert r.status_code == 200
    assert r.json()["status"] == "ESTORNADO"


def test_cancelamento(client):
    p = criar(client)
    r = client.post(f"/pagamentos/{p['id']}/cancelar")
    assert r.status_code == 200
    assert r.json()["status"] == "CANCELADO"


def test_transicao_invalida(client):
    p = criar(client)
    r = client.post(f"/pagamentos/{p['id']}/capturar")  # nao autorizado
    assert r.status_code == 409


def test_idempotencia(client):
    a = criar(client, key="abc-123")
    b = criar(client, key="abc-123")
    assert a["id"] == b["id"]
    r = client.get("/pagamentos")
    assert len(r.json()) == 1
