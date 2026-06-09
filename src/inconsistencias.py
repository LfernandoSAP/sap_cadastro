from __future__ import annotations

import pandas as pd


def _valores_distintos(serie: pd.Series) -> list[str]:
    return sorted(str(v) for v in serie.dropna().unique() if str(v).strip())


def detectar_inconsistencias(base: pd.DataFrame) -> pd.DataFrame:
    alertas = []

    for campo in ["CAS", "DCB"]:
        dados = base[base[campo].astype(str).str.strip() != ""]
        for valor, grupo in dados.groupby(campo, dropna=True):
            ncms = _valores_distintos(grupo["NCM"])
            controlados = _valores_distintos(grupo["Controlado"])
            codigos = _valores_distintos(grupo["Código Material"])

            if len(ncms) > 1:
                alertas.append(
                    {
                        "tipo_alerta": "Divergência fiscal",
                        "campo": campo,
                        "valor": valor,
                        "valores_divergentes": ", ".join(ncms),
                        "materiais": ", ".join(codigos),
                        "mensagem": f"Mesmo {campo} com NCM diferente.",
                    }
                )

            if len(controlados) > 1:
                alertas.append(
                    {
                        "tipo_alerta": "Divergência regulatória/técnica",
                        "campo": campo,
                        "valor": valor,
                        "valores_divergentes": ", ".join(controlados),
                        "materiais": ", ".join(codigos),
                        "mensagem": f"Mesmo {campo} com classificação de controlado diferente.",
                    }
                )

    return pd.DataFrame(
        alertas,
        columns=["tipo_alerta", "campo", "valor", "valores_divergentes", "materiais", "mensagem"],
    )

