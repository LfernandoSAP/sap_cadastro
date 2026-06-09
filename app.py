from __future__ import annotations

import pandas as pd
import streamlit as st

from main import montar_base_simulada
from src.carregar_dados import carregar_e_cruzar_dados, cruzar_dataframes
from src.consulta import consulta_materiais
from src.decisao import avaliar_cadastro, configurar_base
from src.inconsistencias import detectar_inconsistencias


st.set_page_config(page_title="Cadastro SAP - Substâncias Químicas", layout="wide")


@st.cache_data(show_spinner=False)
def carregar_base_padrao() -> pd.DataFrame:
    base = carregar_e_cruzar_dados()
    if base is None:
        return montar_base_simulada()
    return base


def carregar_uploads() -> pd.DataFrame | None:
    geral = st.session_state.get("upload_geral")
    centro = st.session_state.get("upload_centro")
    if not geral or not centro:
        return None
    df_geral = pd.read_excel(geral, dtype=str)
    df_centro = pd.read_excel(centro, dtype=str)
    return cruzar_dataframes(df_geral, df_centro)


def mostrar_metricas(base: pd.DataFrame, alertas: pd.DataFrame) -> None:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Linhas cruzadas", f"{len(base):,}".replace(",", "."))
    col2.metric("Materiais", f"{base['Código Material'].nunique():,}".replace(",", "."))
    col3.metric("CAS distintos", f"{base[base['CAS'] != '']['CAS'].nunique():,}".replace(",", "."))
    col4.metric("Alertas", f"{len(alertas):,}".replace(",", "."))


def tela_decisao(base: pd.DataFrame) -> None:
    st.subheader("Avaliar novo cadastro")

    with st.form("form_decisao"):
        col1, col2, col3 = st.columns(3)
        cas = col1.text_input("CAS", value="77-86-1")
        dcb = col2.text_input("DCB")
        unidade = col3.text_input("Unidade de medida", value="G")

        col4, col5 = st.columns(2)
        tipo = col4.selectbox("Tipo de material", ["ROH", "PARE", "FERT", "HALB"], index=1)
        centros = sorted([c for c in base["Centro"].dropna().unique() if str(c).strip()])
        centro = col5.selectbox("Centro", centros, index=centros.index("Campinas") if "Campinas" in centros else 0)

        enviado = st.form_submit_button("Avaliar cadastro", type="primary")

    if enviado:
        configurar_base(base)
        resultado = avaliar_cadastro(cas, dcb, unidade, tipo, centro)

        st.success(resultado["decisao"])
        st.write(f"**Cenário:** {resultado['cenario']}")
        st.write(f"**Justificativa:** {resultado['justificativa']}")

        col_a, col_b = st.columns([1, 2])
        with col_a:
            st.write("**Atributos comparados**")
            st.json(resultado["atributos_comparados"])
        with col_b:
            st.write("**Materiais relacionados**")
            if resultado["materiais_relacionados"]:
                st.dataframe(pd.DataFrame(resultado["materiais_relacionados"]), use_container_width=True)
            else:
                st.info("Nenhum material relacionado encontrado.")


def tela_consulta(base: pd.DataFrame) -> None:
    st.subheader("Consulta de materiais")
    col1, col2, col3 = st.columns(3)
    descricao = col1.text_input("Descrição")
    cas = col2.text_input("CAS", key="consulta_cas")
    dcb = col3.text_input("DCB", key="consulta_dcb")

    col4, col5, col6 = st.columns(3)
    unidade = col4.text_input("Unidade de medida")
    tipo = col5.text_input("Tipo de material")
    centro = col6.text_input("Centro")

    resultado = consulta_materiais(base, descricao, cas, dcb, unidade, tipo, centro)
    st.caption(f"{len(resultado)} registro(s) encontrado(s)")
    st.dataframe(resultado.head(500), use_container_width=True)


def tela_inconsistencias(alertas: pd.DataFrame) -> None:
    st.subheader("Inconsistências cadastrais")
    tipo = st.multiselect(
        "Filtrar por tipo de alerta",
        options=sorted(alertas["tipo_alerta"].unique()) if not alertas.empty else [],
        default=sorted(alertas["tipo_alerta"].unique()) if not alertas.empty else [],
    )
    filtrado = alertas[alertas["tipo_alerta"].isin(tipo)] if tipo else alertas
    st.dataframe(filtrado, use_container_width=True)
    st.download_button(
        "Baixar inconsistências em CSV",
        data=filtrado.to_csv(index=False).encode("utf-8-sig"),
        file_name="relatorio_inconsistencias.csv",
        mime="text/csv",
    )


st.title("Cadastro SAP - Substâncias Químicas")

with st.sidebar:
    st.header("Base de dados")
    st.file_uploader("Dados Geral.xlsx", type=["xlsx"], key="upload_geral")
    st.file_uploader("Dados de Centro.xlsx", type=["xlsx"], key="upload_centro")
    usar_simulada = st.checkbox("Usar base simulada", value=False)
    st.caption("Sem upload, a aplicação usa os Excel encontrados no projeto.")

try:
    if usar_simulada:
        base = montar_base_simulada()
    else:
        base_upload = carregar_uploads()
        base = base_upload if base_upload is not None else carregar_base_padrao()
except Exception as exc:
    st.error(f"Não foi possível carregar a base: {exc}")
    st.stop()

alertas = detectar_inconsistencias(base)
mostrar_metricas(base, alertas)

aba_decisao, aba_consulta, aba_inconsistencias = st.tabs(
    ["Decisão de cadastro", "Consulta", "Inconsistências"]
)

with aba_decisao:
    tela_decisao(base)

with aba_consulta:
    tela_consulta(base)

with aba_inconsistencias:
    tela_inconsistencias(alertas)

