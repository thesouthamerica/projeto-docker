from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Float, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Configuração do Banco (Puxando as variáveis que definimos no Docker Compose)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/produtos_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modelo da Tabela no Banco
class ProdutoDB(Base):
    __tablename__ = "produtos"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String)
    preco = Column(Float)

# Cria a tabela no banco de dados se ela não existir
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Modelo de dados para a API (o que o usuário envia)
class ProdutoSchema(BaseModel):
    nome: str
    preco: float

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/produtos")
def criar_produto(produto: ProdutoSchema):
    db = SessionLocal()
    novo_produto = ProdutoDB(nome=produto.nome, preco=produto.preco)
    db.add(novo_produto)
    db.commit()
    db.refresh(novo_produto)
    db.close()
    return novo_produto

@app.get("/produtos")
def listar_produtos():
    db = SessionLocal()
    produtos = db.query(ProdutoDB).all()
    db.close()
    return produtos