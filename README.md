# API de Pagamentos (simulada)

Esse projeto simula um fluxo básico de gateway de pagamento. A ideia foi praticar regras de transição de status (parecido com o que acontece em integrações de pagamento de verdade) e também idempotência na criação.

## Fluxo
`CRIADO -> AUTORIZADO -> CAPTURADO -> ESTORNADO`  
Também dá pra cancelar quando ainda está em `CRIADO` ou `AUTORIZADO`.

## O que a API faz
- cria pagamento (`POST /pagamentos`)
- consulta por id e lista (`GET /pagamentos/{id}`, `GET /pagamentos`)
- autoriza / captura / cancela / estorna
- aceita `Idempotency-Key` no POST para não duplicar pagamento quando a mesma requisição é repetida

## Endpoints
| Método | Rota | Ação |
|---|---|---|
| POST | `/pagamentos` | cria pagamento |
| GET | `/pagamentos` | lista |
| GET | `/pagamentos/{id}` | consulta |
| POST | `/pagamentos/{id}/autorizar` | autoriza |
| POST | `/pagamentos/{id}/capturar` | captura |
| POST | `/pagamentos/{id}/cancelar` | cancela |
| POST | `/pagamentos/{id}/estornar` | estorna |

## Rodando
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Testes
```bash
pytest -q
```

Stack: FastAPI, SQLAlchemy, Pydantic, Pytest.
