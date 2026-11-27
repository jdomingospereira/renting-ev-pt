import streamlit as st
import pandas as pd
import requests
import io
import os

st.set_page_config(page_title="Renting EV Portugal", page_icon="⚡", layout="wide")

FICHEIRO_DADOS = "historico_renting.csv"

st.title("⚡ Comparador Renting 100% Elétrico (PT)")

col_btn1, col_btn2 = st.columns(2)
with col_btn1:
    if st.button("🔄 Atualizar Dados Agora", use_container_width=True, type="primary"):
        token = st.secrets.get("GITHUB_TOKEN", "")
        repo = st.secrets.get("GITHUB_REPO", "")
        if token and repo:
            url_api = f"https://github.com{repo}/actions/workflows/atualizar.yml/dispatches"
            headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.v3+json"}
            resp = requests.post(url_api, json={"ref": "main"}, headers=headers)
            if resp.status_code == 204:
                st.success("Extração iniciada na nuvem! Aguarda ~1 minuto e recarrega a página.")
            else:
                st.error(f"Erro ao disparar: {resp.status_code}")
        else:
            st.warning("Configura GITHUB_TOKEN e GITHUB_REPO nos Secrets do Streamlit.")

if not os.path.exists(FICHEIRO_DADOS):
    st.info("Ainda não existem dados extraídos. Vai ao separador Actions no GitHub e corre o workflow pela primeira vez.")
    st.stop()

df_historico = pd.read_csv(FICHEIRO_DADOS)
ultima_data = df_historico["Data"].max()
df_atual = df_historico[df_historico["Data"] == ultima_data].copy()

with col_btn2:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df_atual.to_excel(writer, sheet_name="Ranking_Atual", index=False)
        for op in df_historico["Operador"].unique():
            df_historico[df_historico["Operador"] == op].to_excel(writer, sheet_name=str(op)[:31], index=False)
    st.download_button("📥 Exportar Excel Completo", data=buffer.getvalue(), file_name=f"renting_ev_{ultima_data}.xlsx", use_container_width=True)

st.caption(f"Última atualização: **{ultima_data}** | Propostas ativas: **{len(df_atual)}**")

with st.expander("🎯 APERTAR (Filtros Eliminatórios)", expanded=True):
    c1, c2 = st.columns(2)
    with c1:
        renda_max = st.number_input("Renda Máx. sem IVA (€)", min_value=100, max_value=3000, value=650, step=25)
        mala_min = st.number_input("Mala Chapeleira Mín. (L)", min_value=0, max_value=1200, value=350, step=20)
        so_cam360 = st.checkbox("Exigir Câmara 360º", value=False)
    with c2:
        wltp_min = st.number_input("Autonomia WLTP Mín. (km)", min_value=0, max_value=1000, value=400, step=25)
        segmentos_disp = sorted(df_atual["Segmento"].unique().tolist())
        segs_escolhidos = st.multiselect("Segmentos", segmentos_disp, default=segmentos_disp)
        operadores_disp = sorted(df_atual["Operador"].unique().tolist())
        ops_escolhidos = st.multiselect("Operadores", operadores_disp, default=operadores_disp)

with st.expander("⚖️ PONTUAR (Pesos da Tua Preferência)", expanded=False):
    p_renda = st.slider("Peso Renda Mensal (%)", 0, 100, 25)
    p_wltp = st.slider("Peso Autonomia WLTP (%)", 0, 100, 25)
    p_mala = st.slider("Peso Mala Chapeleira + Frunk (%)", 0, 100, 20)
    p_conforto = st.slider("Peso Conforto & Insonorização (%)", 0, 100, 20)
    p_carga = st.slider("Peso Carregamento DC/AC (%)", 0, 100, 10)

df_filtrado = df_atual[
    (df_atual["Renda sem IVA (€)"] <= renda_max) &
    (df_atual["Mala Chapeleira (L)"] >= mala_min) &
    (df_atual["WLTP Comb. (km)"] >= wltp_min) &
    (df_atual["Segmento"].isin(segs_escolhidos)) &
    (df_atual["Operador"].isin(ops_escolhidos))
].copy()

if so_cam360:
    df_filtrado = df_filtrado[df_filtrado["Câmara 360º"] == "Sim"]

if df_filtrado.empty:
    st.warning("Nenhuma proposta passou nos filtros atuais. Alarga os critérios acima.")
    st.stop()

soma_pesos = max(p_renda + p_wltp + p_mala + p_conforto + p_carga, 1)

s_renda = (df_filtrado["Renda sem IVA (€)"].min() / df_filtrado["Renda sem IVA (€)"]) * 100
s_wltp = (df_filtrado["WLTP Comb. (km)"] / max(df_filtrado["WLTP Comb. (km)"].max(), 1)) * 100
mala_total = df_filtrado["Mala Chapeleira (L)"] + (df_filtrado["Frunk (L)"] * 0.5)
s_mala = (mala_total / max(mala_total.max(), 1)) * 100
s_conf = ((df_filtrado["Conforto (1-10)"] + df_filtrado["Insonorização (1-10)"]) / 20) * 100
s_carga = (df_filtrado["Carga DC (kW)"] / max(df_filtrado["Carga DC (kW)"].max(), 1)) * 100

df_filtrado["Score"] = (
    (s_renda * p_renda + s_wltp * p_wltp + s_mala * p_mala + s_conf * p_conforto + s_carga * p_carga) / soma_pesos
).round(1)

df_filtrado = df_filtrado.sort_values(by="Score", ascending=False)

st.subheader(f"🏆 Top Propostas ({len(df_filtrado)} aprovadas)")
colunas_visiveis = [
    "Score", "Operador", "Modelo", "Segmento", "Renda sem IVA (€)", "Variação (€)",
    "Mala Chapeleira (L)", "Frunk (L)", "WLTP Comb. (km)", "Carga DC (kW)", "Carga AC (kW)",
    "Câmara 360º", "Conforto (1-10)", "Insonorização (1-10)", "Km Anuais"
]
st.dataframe(df_filtrado[colunas_visiveis], use_container_width=True, hide_index=True)

st.subheader("📈 Evolução de Preços no Tempo")
modelo_hist = st.selectbox("Escolhe um modelo para ver o histórico de rendas:", sorted(df_historico["Modelo"].unique()))
df_m = df_historico[df_historico["Modelo"] == modelo_hist].pivot_table(index="Data", columns="Operador", values="Renda sem IVA (€)")
st.line_chart(df_m)
