from __future__ import annotations

import pandas as pd

from .carregar_dados import COLUNAS_SAIDA
from .normalizar import (
    chave_texto,
    normalizar_centro,
    normalizar_identificador,
    normalizar_tipo_material,
    normalizar_unidade,
    valor_exibicao,
)


def consulta_materiais(
    base: pd.DataFrame,
    descricao: str | None = None,
    cas: str | None = None,
    dcb: str | None = None,
    unidade_medida: str | None = None,
    tipo_material: str | None = None,
    centro: str | None = None,
) -> pd.DataFrame:
    filtro = pd.Series(True, index=base.index)

    if descricao:
        filtro &= base["_descricao_busca"].str.contains(chave_texto(descricao), na=False)
    if cas:
        filtro &= base["CAS"] == normalizar_identificador(cas)
    if dcb:
        filtro &= base["DCB"] == normalizar_identificador(dcb)
    if unidade_medida:
        filtro &= base["_um_norm"] == normalizar_unidade(unidade_medida)
    if tipo_material:
        filtro &= base["_tipo_norm"] == normalizar_tipo_material(tipo_material)
    if centro:
        filtro &= base["_centro_norm"] == normalizar_centro(centro)

    resultado = base.loc[filtro, COLUNAS_SAIDA].copy()
    return resultado.map(valor_exibicao)

