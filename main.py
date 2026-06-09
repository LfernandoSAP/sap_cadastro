from __future__ import annotations

import pandas as pd

from src.carregar_dados import carregar_e_cruzar_dados
from src.consulta import consulta_materiais
from src.decisao import avaliar_cadastro, configurar_base
from src.inconsistencias import detectar_inconsistencias
from src.normalizar import preparar_dataframe


def montar_base_simulada() -> pd.DataFrame:
    dados = [
        {
            "Código Material": "1001",
            "Descrição": "SUBSTANCIA ALFA",
            "Tipo de Material": "ROH - Matéria Prima",
            "Unidade de Medida": "KG",
            "Centro": "Campinas",
            "CAS": "50-00-0",
            "DCB": "00001",
            "NCM": "1111.11.11",
            "Controlado": "",
        },
        {
            "Código Material": "1002",
            "Descrição": "SUBSTANCIA ALFA OUTRO CENTRO",
            "Tipo de Material": "ROH - Matéria Prima",
            "Unidade de Medida": "KG",
            "Centro": "Ribeirão Preto",
            "CAS": "51-00-0",
            "DCB": "00002",
            "NCM": "1111.11.11",
            "Controlado": "",
        },
        {
            "Código Material": "1003",
            "Descrição": "SUBSTANCIA BETA",
            "Tipo de Material": "ROH - Matéria Prima",
            "Unidade de Medida": "G",
            "Centro": "Campinas",
            "CAS": "52-00-0",
            "DCB": "00003",
            "NCM": "2222.22.22",
            "Controlado": "",
        },
        {
            "Código Material": "1004",
            "Descrição": "SUBSTANCIA GAMA PRODUTO",
            "Tipo de Material": "FERT - Produto acabado",
            "Unidade de Medida": "KG",
            "Centro": "Campinas",
            "CAS": "53-00-0",
            "DCB": "00004",
            "NCM": "3333.33.33",
            "Controlado": "",
        },
        {
            "Código Material": "1005",
            "Descrição": "SUBSTANCIA DELTA REAGENTE",
            "Tipo de Material": "PARE - Padrão e Reagente",
            "Unidade de Medida": "ML",
            "Centro": "Campinas",
            "CAS": "54-00-0",
            "DCB": "00005",
            "NCM": "4444.44.44",
            "Controlado": "",
        },
        {
            "Código Material": "440595",
            "Descrição": "TROMETAMINA",
            "Tipo de Material": "PARE - Padrão e Reagente",
            "Unidade de Medida": "G",
            "Centro": "Campinas",
            "CAS": "77-86-1",
            "DCB": "",
            "NCM": "2922.19.99",
            "Controlado": "",
        },
        {
            "Código Material": "460118",
            "Descrição": "TROMETHAMINE",
            "Tipo de Material": "PARE - Padrão e Reagente",
            "Unidade de Medida": "G",
            "Centro": "Ribeirão Preto",
            "CAS": "77-86-1",
            "DCB": "",
            "NCM": "2922.19.99",
            "Controlado": "Controlado",
        },
        {
            "Código Material": "630630",
            "Descrição": "TROMETAMOL",
            "Tipo de Material": "ROH - Matéria Prima",
            "Unidade de Medida": "KG",
            "Centro": "Campinas",
            "CAS": "77-86-1",
            "DCB": "08971",
            "NCM": "9999.99.99",
            "Controlado": "",
        },
        {
            "Código Material": "140778",
            "Descrição": "PREGABALINA 20MG/ML SOL ORAL 225ML",
            "Tipo de Material": "FERT - Produto acabado",
            "Unidade de Medida": "UN",
            "Centro": "Campinas",
            "CAS": "148553-50-8",
            "DCB": "07343",
            "NCM": "3004.90.39",
            "Controlado": "Controlado",
        },
        {
            "Código Material": "140778",
            "Descrição": "PREGABALINA 20MG/ML SOL ORAL 225ML",
            "Tipo de Material": "FERT - Produto acabado",
            "Unidade de Medida": "UN",
            "Centro": "Ribeirão Preto",
            "CAS": "148553-50-8",
            "DCB": "07343",
            "NCM": "3822.00.90",
            "Controlado": "Controlado",
        },
    ]
    return preparar_dataframe(pd.DataFrame(dados))


def imprimir_decisao(titulo: str, entrada: dict[str, str]) -> None:
    print("\n" + "=" * 80)
    print(titulo)
    print("-" * 80)
    print(f"Entrada: {entrada}")
    resultado = avaliar_cadastro(**entrada)
    print(f"Cenário: {resultado['cenario']}")
    print(f"Decisão: {resultado['decisao']}")
    print(f"Atributos comparados: {resultado['atributos_comparados']}")
    print(f"Justificativa: {resultado['justificativa']}")
    print("Materiais relacionados:")
    relacionados = resultado["materiais_relacionados"]
    if relacionados:
        for item in relacionados[:8]:
            print(f"  - {item}")
        if len(relacionados) > 8:
            print(f"  ... +{len(relacionados) - 8} registros")
    else:
        print("  N/D")


def demonstrar_sete_cenarios() -> None:
    cenarios = [
        (
            "Cenário 1 - duplicidade no mesmo centro",
            {
                "cas": "50-00-0",
                "dcb": "00001",
                "unidade_medida": "KG",
                "tipo_material": "ROH",
                "centro": "Campinas",
            },
        ),
        (
            "Cenário 2 - similar em outro centro",
            {
                "cas": "51-00-0",
                "dcb": "00002",
                "unidade_medida": "KG",
                "tipo_material": "ROH",
                "centro": "Campinas",
            },
        ),
        (
            "Cenário 3 - mesma substância, nova unidade",
            {
                "cas": "52-00-0",
                "dcb": "00003",
                "unidade_medida": "KG",
                "tipo_material": "ROH",
                "centro": "Campinas",
            },
        ),
        (
            "Cenário 4 - mesma substância, novo tipo",
            {
                "cas": "53-00-0",
                "dcb": "00004",
                "unidade_medida": "KG",
                "tipo_material": "ROH",
                "centro": "Campinas",
            },
        ),
        (
            "Cenário 5 - nova unidade e novo tipo",
            {
                "cas": "54-00-0",
                "dcb": "00005",
                "unidade_medida": "KG",
                "tipo_material": "ROH",
                "centro": "Campinas",
            },
        ),
        (
            "Cenário 6 - identificadores não encontrados",
            {
                "cas": "99-99-9",
                "dcb": "99999",
                "unidade_medida": "KG",
                "tipo_material": "ROH",
                "centro": "Campinas",
            },
        ),
        (
            "Cenário 7 - CAS e DCB ausentes",
            {
                "cas": "",
                "dcb": "",
                "unidade_medida": "KG",
                "tipo_material": "ROH",
                "centro": "Campinas",
            },
        ),
    ]

    for titulo, entrada in cenarios:
        imprimir_decisao(titulo, entrada)


def imprimir_inconsistencias(base: pd.DataFrame) -> pd.DataFrame:
    alertas = detectar_inconsistencias(base)
    print("\n" + "=" * 80)
    print("INCONSISTÊNCIAS CADASTRAIS")
    print("-" * 80)
    if alertas.empty:
        print("Nenhuma inconsistência encontrada.")
        return alertas

    print(f"Total de alertas encontrados: {len(alertas)}")
    for _, alerta in alertas.head(40).iterrows():
        print(
            f"- {alerta['tipo_alerta']} | {alerta['campo']}={alerta['valor']} | "
            f"{alerta['valores_divergentes']} | materiais: {alerta['materiais']}"
        )
    if len(alertas) > 40:
        print(f"... +{len(alertas) - 40} alertas gravados no CSV.")
    return alertas


def imprimir_exemplos_reais(base: pd.DataFrame, alertas: pd.DataFrame) -> None:
    print("\n" + "=" * 80)
    print("EXEMPLOS REAIS DO CASE")
    print("-" * 80)

    trometamina = alertas[(alertas["campo"] == "CAS") & (alertas["valor"] == "77-86-1")]
    print("CAS 77-86-1 - Trometamina")
    if trometamina.empty:
        print("  Nenhum alerta encontrado.")
    else:
        for _, alerta in trometamina.iterrows():
            print(
                f"  - {alerta['tipo_alerta']}: {alerta['mensagem']} "
                f"Valores: {alerta['valores_divergentes']} | materiais: {alerta['materiais']}"
            )

    material_140778 = base[base["Código Material"] == "140778"]
    print("\nMaterial 140778 - NCM por centro")
    if material_140778.empty:
        print("  Material não encontrado.")
    else:
        for _, item in material_140778[["Centro", "NCM", "CAS", "DCB"]].drop_duplicates().iterrows():
            print(f"  - Centro: {item['Centro']} | NCM: {item['NCM']} | CAS: {item['CAS']} | DCB: {item['DCB']}")

        valores_cas = set(material_140778["CAS"].dropna().astype(str))
        valores_dcb = set(material_140778["DCB"].dropna().astype(str))
        alertas_material = alertas[
            ((alertas["campo"] == "CAS") & (alertas["valor"].isin(valores_cas)))
            | ((alertas["campo"] == "DCB") & (alertas["valor"].isin(valores_dcb)))
        ]
        for _, alerta in alertas_material.iterrows():
            if alerta["tipo_alerta"] == "Divergência fiscal":
                print(
                    f"  - {alerta['tipo_alerta']}: {alerta['mensagem']} "
                    f"Valores: {alerta['valores_divergentes']}"
                )


def main() -> None:
    base_real = carregar_e_cruzar_dados()
    base_demo = montar_base_simulada()

    if base_real is not None:
        print(f"\nBase real carregada: {len(base_real)} linhas cruzadas.")
        base_decisao = pd.concat([base_demo, base_real], ignore_index=True)
        base_inconsistencias = base_real
    else:
        base_decisao = base_demo
        base_inconsistencias = base_demo

    configurar_base(base_decisao)
    demonstrar_sete_cenarios()

    print("\n" + "=" * 80)
    print("CONSULTA DE APOIO POR DESCRIÇÃO")
    print("-" * 80)
    consulta = consulta_materiais(base_decisao, descricao="trometamina")
    print(consulta.head(10).to_string(index=False))

    alertas = imprimir_inconsistencias(base_inconsistencias)
    imprimir_exemplos_reais(base_inconsistencias, alertas)
    alertas.to_csv("relatorio_inconsistencias.csv", index=False, encoding="utf-8-sig")

    with open("relatorio_resumo.txt", "w", encoding="utf-8") as arquivo:
        arquivo.write("Protótipo SAP - resumo da execução\n")
        arquivo.write(f"Linhas na base de decisão: {len(base_decisao)}\n")
        arquivo.write(f"Alertas de inconsistência: {len(alertas)}\n")
        arquivo.write("Consulte relatorio_inconsistencias.csv para a lista completa.\n")

    print("\nRelatórios gerados: relatorio_inconsistencias.csv e relatorio_resumo.txt")


if __name__ == "__main__":
    main()
