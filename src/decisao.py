from __future__ import annotations

import pandas as pd

from .carregar_dados import COLUNAS_SAIDA
from .normalizar import (
    normalizar_centro,
    normalizar_identificador,
    normalizar_tipo_material,
    normalizar_unidade,
    valor_exibicao,
)


BASE_DADOS: pd.DataFrame | None = None


def configurar_base(base: pd.DataFrame) -> None:
    global BASE_DADOS
    BASE_DADOS = base


def _base_obrigatoria() -> pd.DataFrame:
    if BASE_DADOS is None:
        raise RuntimeError("Base de dados não configurada. Chame configurar_base(base).")
    return BASE_DADOS


def _registros(lista: pd.DataFrame) -> list[dict[str, str]]:
    return lista[COLUNAS_SAIDA].map(valor_exibicao).to_dict(orient="records")


def _resultado(
    decisao: str,
    cenario: str,
    atributos: dict[str, object],
    justificativa: str,
    relacionados: pd.DataFrame,
) -> dict[str, object]:
    return {
        "decisao": decisao,
        "cenario": cenario,
        "atributos_comparados": atributos,
        "justificativa": justificativa,
        "materiais_relacionados": _registros(relacionados),
    }


def avaliar_cadastro(cas, dcb, unidade_medida, tipo_material, centro):
    """Recebe os dados de uma solicitação de cadastro e retorna a decisão sugerida."""
    base = _base_obrigatoria()

    cas_norm = normalizar_identificador(cas)
    dcb_norm = normalizar_identificador(dcb)
    um_norm = normalizar_unidade(unidade_medida)
    tipo_norm = normalizar_tipo_material(tipo_material)
    centro_norm = normalizar_centro(centro)

    atributos_base = {
        "CAS informado": bool(cas_norm),
        "DCB informado": bool(dcb_norm),
        "Unidade solicitada": um_norm or "N/D",
        "Tipo solicitado": tipo_norm or "N/D",
        "Centro solicitado": centro_norm or "N/D",
    }

    if not cas_norm and not dcb_norm:
        return _resultado(
            "Solicitar complemento técnico",
            "7 - CAS e DCB ausentes na solicitação",
            atributos_base,
            "A solicitação não informou CAS nem DCB; não há identificador técnico suficiente para análise.",
            base.iloc[0:0],
        )

    filtro = pd.Series(False, index=base.index)
    identificadores = []
    if cas_norm:
        filtro |= base["CAS"] == cas_norm
        identificadores.append(f"CAS={cas_norm}")
    if dcb_norm:
        filtro |= base["DCB"] == dcb_norm
        identificadores.append(f"DCB={dcb_norm}")

    relacionados = base.loc[filtro].copy()
    atributos = {
        **atributos_base,
        "Identificadores usados": ", ".join(identificadores),
        "Materiais encontrados": int(relacionados["Código Material"].nunique()) if not relacionados.empty else 0,
    }

    if relacionados.empty:
        return _resultado(
            "Criar novo cadastro",
            "6 - CAS e DCB não encontrados na base",
            atributos,
            "Nenhum material existente foi encontrado com o CAS ou DCB informado.",
            relacionados,
        )

    relacionados["_um_bate"] = relacionados["_um_norm"] == um_norm
    relacionados["_tipo_bate"] = relacionados["_tipo_norm"] == tipo_norm
    relacionados["_centro_bate"] = relacionados["_centro_norm"] == centro_norm

    atributos.update(
        {
            "Existe UM igual": bool(relacionados["_um_bate"].any()),
            "Existe tipo igual": bool(relacionados["_tipo_bate"].any()),
            "Existe centro igual": bool(relacionados["_centro_bate"].any()),
        }
    )

    regras = [
        (
            relacionados["_um_bate"] & relacionados["_tipo_bate"] & relacionados["_centro_bate"],
            "Duplicidade - não cadastrar novo código",
            "1 - UM igual, tipo igual e centro igual",
            "Foi encontrado material com mesmo identificador técnico, mesma unidade de medida, mesmo tipo de material e mesmo centro.",
        ),
        (
            relacionados["_um_bate"] & relacionados["_tipo_bate"] & ~relacionados["_centro_bate"],
            "Similar em outro centro - avaliar extensão/cópia",
            "2 - UM igual, tipo igual e centro diferente",
            "Foi encontrado material equivalente em outro centro; avaliar extensão ou cópia para o centro solicitado.",
        ),
        (
            ~relacionados["_um_bate"] & relacionados["_tipo_bate"],
            "Cadastrar cópia com nova unidade de medida",
            "3 - UM diferente e tipo igual",
            "Foi encontrada a mesma substância para o mesmo tipo de material, mas com unidade de medida diferente.",
        ),
        (
            relacionados["_um_bate"] & ~relacionados["_tipo_bate"],
            "Cadastrar cópia com novo tipo de material",
            "4 - UM igual e tipo diferente",
            "Foi encontrada a mesma substância com a mesma unidade, mas com finalidade/tipo de material diferente.",
        ),
        (
            ~relacionados["_um_bate"] & ~relacionados["_tipo_bate"],
            "Cadastrar cópia revisando unidade de medida e tipo de material",
            "5 - UM diferente e tipo diferente",
            "Foi encontrada a mesma substância, mas unidade de medida e tipo de material diferem da solicitação.",
        ),
    ]

    for mascara, decisao, cenario, justificativa in regras:
        if bool(mascara.any()):
            return _resultado(decisao, cenario, atributos, justificativa, relacionados.loc[mascara])

    return _resultado(
        "Criar novo cadastro",
        "6 - CAS e DCB não encontrados na base",
        atributos,
        "Nenhuma regra de similaridade foi acionada.",
        relacionados,
    )

