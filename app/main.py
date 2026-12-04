from fastapi import FastAPI
from app.database import Base, engine
from app.routers import pagamentos

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API de Pagamentos Simulada", version="1.0.0")
app.include_router(pagamentos.router)


@app.get("/health")
def health():
    return {"status": "ok"}
