from __future__ import annotations

from pathlib import Path

import pandas as pd

from .normalizar import preparar_dataframe


COLUNAS_SAIDA = [
    "Código Material",
    "Descrição",
    "Tipo de Material",
    "Unidade de Medida",
    "Centro",
    "CAS",
    "DCB",
    "NCM",
    "Controlado",
]


def _ler_excel(caminho: Path) -> pd.DataFrame:
    df = pd.read_excel(caminho, dtype=str)
    print(f"Arquivo lido: {caminho}")
    print(f"Colunas detectadas: {list(df.columns)}")
    return df


def _candidatos_arquivo(base_dir: Path, nomes: list[str]) -> list[Path]:
    caminhos = []
    for nome in nomes:
        caminhos.extend(base_dir.glob(nome))
        caminhos.extend((base_dir / "extracted_attachments").glob(nome))
    return [p for p in caminhos if p.exists()]


def localizar_arquivos(base_dir: str | Path = ".") -> tuple[Path | None, Path | None]:
    base_dir = Path(base_dir)
    geral = _candidatos_arquivo(
        base_dir,
        ["Dados Geral.xlsx", "*Geral*.xlsx", "Microsoft_Excel_Worksheet.xlsx"],
    )
    centro = _candidatos_arquivo(
        base_dir,
        ["Dados de Centro.xlsx", "*Centro*.xlsx", "Microsoft_Excel_Worksheet1.xlsx"],
    )
    return (geral[0] if geral else None, centro[0] if centro else None)


def carregar_e_cruzar_dados(
    arquivo_geral: str | Path | None = None,
    arquivo_centro: str | Path | None = None,
    base_dir: str | Path = ".",
) -> pd.DataFrame | None:
    if arquivo_geral is None or arquivo_centro is None:
        localizado_geral, localizado_centro = localizar_arquivos(base_dir)
        arquivo_geral = arquivo_geral or localizado_geral
        arquivo_centro = arquivo_centro or localizado_centro

    if not arquivo_geral or not arquivo_centro:
        print("Arquivos Excel não encontrados. A demonstração usará dados simulados.")
        return None

    geral = preparar_dataframe(_ler_excel(Path(arquivo_geral)))
    centro = preparar_dataframe(_ler_excel(Path(arquivo_centro)))

    colunas_geral = [
        "Código Material",
        "Descrição",
        "Tipo de Material",
        "Unidade de Medida",
        "CAS",
        "DCB",
        "Controlado",
    ]
    colunas_centro = ["Código Material", "Centro", "NCM"]

    cruzado = pd.merge(
        geral[colunas_geral],
        centro[colunas_centro],
        on="Código Material",
        how="left",
        validate="one_to_many",
    )
    return preparar_dataframe(cruzado)


def cruzar_dataframes(df_geral: pd.DataFrame, df_centro: pd.DataFrame) -> pd.DataFrame:
    geral = preparar_dataframe(df_geral)
    centro = preparar_dataframe(df_centro)

    colunas_geral = [
        "Código Material",
        "Descrição",
        "Tipo de Material",
        "Unidade de Medida",
        "CAS",
        "DCB",
        "Controlado",
    ]
    colunas_centro = ["Código Material", "Centro", "NCM"]

    cruzado = pd.merge(
        geral[colunas_geral],
        centro[colunas_centro],
        on="Código Material",
        how="left",
        validate="one_to_many",
    )
    return preparar_dataframe(cruzado)
