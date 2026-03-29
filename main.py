from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import create_all, Column, Integer, String, Float, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/produtos_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Produto(Base):
    __tablename__ = "produtos"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String)
    preco = Column(Float)

Base.metadata.create_all(bind=engine)

app = FastAPI()

class ProdutoCreate(BaseModel):
    nome: str
    preco: float

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/produtos")
def criar_produto(produto: ProdutoCreate):
    db = SessionLocal()
    novo_produto = Produto(nome=produto.nome, preco=produto.preco)
    db.add(novo_produto)
    db.commit()
    db.refresh(novo_produto)
    return novo_produto

@app.get("/produtos")
def listar_produtos():
    db = SessionLocal()
    return db.query(Produto).all()


