# -*- coding: utf-8 -*-
"""
A API do antifraude: o modelo atras de um endereco (a etapa 4 da trilha).

    GET  /health      a API esta viva? tem modelo carregado?
    GET  /modelo      de onde veio o modelo que esta servindo
    POST /prever      pontua pedidos (probabilidade de fraude e a decisao)
    POST /recarregar  le o modelo de novo do object storage (depois de publicar)
    GET  /docs        a documentacao interativa (Swagger): teste pelo navegador

A ideia que vale para qualquer API de modelo na nuvem:

  A API NAO guarda o modelo dentro dela. Ela busca o artefato no object
  storage (lab-modelos/modelo.pkl) - o mesmo .pkl que o notebook publicou.
  Publicar uma versao nova e so subir outro .pkl e chamar /recarregar;
  nenhuma linha daqui muda. E o pedido passa pela MESMA funcao de tipos
  (liga.modelo.arrumar) do treino: e isso que faz a resposta da API ser
  igual a do notebook.
"""
import io
import time
from contextlib import asynccontextmanager
from typing import List, Optional

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, Field

from liga import modelo as mod
from liga import nuvem

CHAVE = "modelo.pkl"
LIMIAR = 0.5  # acima disto, o pedido vai para revisao
_estado = {"modelo": None, "carregado_em": None, "origem": None}


def carregar():
    """Le o modelo do object storage. Devolve None se ainda nao foi publicado."""
    if not nuvem.existe(nuvem.LAB_MODELOS, CHAVE):
        _estado.update(modelo=None, carregado_em=None, origem=None)
        return None
    _estado["modelo"] = joblib.load(io.BytesIO(nuvem.ler_bytes(nuvem.LAB_MODELOS, CHAVE)))
    _estado["carregado_em"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _estado["origem"] = "s3://%s/%s" % (nuvem.LAB_MODELOS, CHAVE)
    return _estado["modelo"]


@asynccontextmanager
async def ao_subir(_):
    try:
        carregar()
    except Exception:           # noqa: BLE001  (sem modelo ainda: a API sobe mesmo assim)
        pass
    yield


app = FastAPI(
    title="Liga Sudoers - API do antifraude na nuvem",
    version="1.0.0",
    lifespan=ao_subir,
    description="Serve o modelo guardado no object storage (lab-modelos/modelo.pkl). Etapa 4 da trilha.",
)


class Pedido(BaseModel):
    id_pedido: Optional[int] = Field(None, description="devolvido na resposta, para casar pedido e nota")
    valor_total: float = Field(..., ge=0)
    qtd_itens: int = Field(..., ge=1)
    peso_kg: Optional[float] = None
    qtd_outras_contas_no_dispositivo: Optional[int] = None
    dias_de_cadastro: Optional[int] = None
    qtd_pedidos_total: Optional[int] = None
    is_dispositivo_novo: Optional[bool] = None
    is_fora_da_area: Optional[bool] = None
    forma_pagamento: Optional[str] = None
    categoria_principal: Optional[str] = None
    uf_compra: Optional[str] = None


class Entrada(BaseModel):
    pedidos: List[Pedido] = Field(..., min_length=1, max_length=1000)


class Nota(BaseModel):
    id_pedido: Optional[int]
    probabilidade: float
    revisar: bool


class Saida(BaseModel):
    origem: str
    limiar: float
    resultados: List[Nota]


@app.get("/health", summary="A API esta viva? Tem modelo carregado?")
def health():
    tem = _estado["modelo"] is not None
    return {"status": "ok", "modelo_carregado": tem,
            "origem": _estado["origem"],
            "aviso": None if tem else "sem modelo: publique lab-modelos/modelo.pkl na etapa 4 e chame POST /recarregar"}


@app.get("/modelo", summary="De onde veio o modelo que esta servindo")
def modelo_info():
    return {"origem": _estado["origem"], "carregado_em": _estado["carregado_em"], "limiar": LIMIAR}


@app.post("/recarregar", summary="Le o modelo de novo do object storage")
def recarregar():
    carregar()
    return health()


@app.post("/prever", response_model=Saida, summary="Pontua pedidos")
def prever(entrada: Entrada):
    m = _estado["modelo"] or carregar()
    if m is None:
        return Saida(origem="", limiar=LIMIAR, resultados=[])
    pedidos = [p.model_dump() for p in entrada.pedidos]
    probas = mod.prever(m, pedidos)
    return Saida(
        origem=_estado["origem"], limiar=LIMIAR,
        resultados=[Nota(id_pedido=p["id_pedido"], probabilidade=float(pr), revisar=bool(pr >= LIMIAR))
                    for p, pr in zip(pedidos, probas)])
