from __future__ import annotations

import re
import unicodedata
from typing import Iterable

import pandas as pd


COLUNAS_ESPERADAS = {
    "codigo_material": "Código Material",
    "descricao": "Descrição",
    "tipo_material": "Tipo de Material",
    "unidade_medida": "Unidade de Medida",
    "centro": "Centro",
    "cas": "CAS",
    "dcb": "DCB",
    "ncm": "NCM",
    "controlado": "Controlado",
}


ALIASES_COLUNAS = {
    "codigo material": "Código Material",
    "cod material": "Código Material",
    "codigo": "Código Material",
    "material": "Código Material",
    "descricao": "Descrição",
    "descrição": "Descrição",
    "tipo de material": "Tipo de Material",
    "tipo material": "Tipo de Material",
    "unidade de medida": "Unidade de Medida",
    "um": "Unidade de Medida",
    "centro": "Centro",
    "cas": "CAS",
    "dcb": "DCB",
    "ncm": "NCM",
    "controlado": "Controlado",
}


def remover_acentos(valor: object) -> str:
    texto = "" if pd.isna(valor) else str(valor)
    normalizado = unicodedata.normalize("NFKD", texto)
    return "".join(ch for ch in normalizado if not unicodedata.combining(ch))


def chave_texto(valor: object) -> str:
    texto = remover_acentos(valor).strip().upper()
    texto = re.sub(r"\s+", " ", texto)
    return texto


def chave_coluna(nome: object) -> str:
    return chave_texto(nome).lower()


def normalizar_codigo(valor: object) -> str:
    if pd.isna(valor):
        return ""
    texto = str(valor).strip()
    if texto.endswith(".0"):
        texto = texto[:-2]
    return texto


def normalizar_identificador(valor: object) -> str:
    if pd.isna(valor):
        return ""
    return str(valor).strip()


def normalizar_unidade(valor: object) -> str:
    return chave_texto(valor)


def normalizar_tipo_material(valor: object) -> str:
    texto = chave_texto(valor)
    if " - " in texto:
        return texto.split(" - ", 1)[0].strip()
    return texto


def normalizar_centro(valor: object) -> str:
    return chave_texto(valor)


def normalizar_controlado(valor: object) -> str:
    texto = chave_texto(valor)
    return "Controlado" if texto == "CONTROLADO" else "Não controlado"


def mapear_colunas(colunas: Iterable[object]) -> dict[str, str]:
    mapeamento = {}
    for coluna in colunas:
        chave = chave_coluna(coluna)
        destino = ALIASES_COLUNAS.get(chave)
        if destino:
            mapeamento[coluna] = destino
    return mapeamento


def preparar_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=mapear_colunas(df.columns)).copy()
    for coluna in COLUNAS_ESPERADAS.values():
        if coluna not in df.columns:
            df[coluna] = pd.NA

    df["Código Material"] = df["Código Material"].map(normalizar_codigo)
    df["Descrição"] = df["Descrição"].fillna("").astype(str).str.strip()
    df["Tipo de Material"] = df["Tipo de Material"].fillna("").astype(str).str.strip()
    df["Unidade de Medida"] = df["Unidade de Medida"].fillna("").astype(str).str.strip()
    df["Centro"] = df["Centro"].fillna("").astype(str).str.strip()
    df["CAS"] = df["CAS"].map(normalizar_identificador)
    df["DCB"] = df["DCB"].map(normalizar_identificador)
    df["NCM"] = df["NCM"].map(normalizar_identificador)
    df["Controlado"] = df["Controlado"].map(normalizar_controlado)

    df["_descricao_busca"] = df["Descrição"].map(chave_texto)
    df["_um_norm"] = df["Unidade de Medida"].map(normalizar_unidade)
    df["_tipo_norm"] = df["Tipo de Material"].map(normalizar_tipo_material)
    df["_centro_norm"] = df["Centro"].map(normalizar_centro)
    return df


def valor_exibicao(valor: object) -> str:
    if pd.isna(valor) or str(valor).strip() == "":
        return "N/D"
    return str(valor)

