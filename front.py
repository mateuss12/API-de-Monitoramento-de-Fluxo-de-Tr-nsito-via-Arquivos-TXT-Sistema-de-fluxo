import streamlit as st
import pandas as pd
import requests
from datetime import datetime

API_DADOS = "http://192.168.1.202:5000/dados"
API_ATUALIZAR = "http://192.168.1.202:5000/atualizar"

st.set_page_config(layout="wide")

st.title("📊 Status dos Equipamentos")

# 🔥 BOTÃO ATUALIZAR
if st.button("🔄 Atualizar dados"):
    try:
        r = requests.get(API_ATUALIZAR)
        if r.status_code == 200:
            st.success("Dados atualizados com sucesso!")
        else:
            st.error("Erro ao atualizar dados")
    except Exception as e:
        st.error(f"Erro: {e}")

# 🔥 BUSCAR DADOS
try:
    response = requests.get(API_DADOS)
    dados_api = response.json()

    dados = dados_api.get("dados")
    ultima_atualizacao = dados_api.get("ultima_atualizacao")

except Exception as e:
    st.error(f"Erro ao conectar API: {e}")
    st.stop()

# 🔥 VALIDAÇÃO
if not dados:
    st.warning("Nenhum dado processado.")
    st.stop()

# 🔥 PROCESSAMENTO
agora = datetime.now()
lista = []

for regional, equipamentos in dados.items():
    for equipamento, dias in equipamentos.items():

        ultima_data = None

        for dia, arquivos in dias.items():
            for arquivo in arquivos:
                try:
                    partes = arquivo.replace(".TXT", "").split("_")

                    data_str = partes[2]
                    hora_str = partes[3]

                    data_hora = datetime.strptime(
                        data_str + hora_str,
                        "%Y%m%d%H%M%S"
                    )

                    if not ultima_data or data_hora > ultima_data:
                        ultima_data = data_hora

                except:
                    continue

        # 🔥 DEFINIÇÃO DE STATUS
        if ultima_data:
            diff = (agora - ultima_data).total_seconds() / 60

            if diff <= 30:
                status = "ONLINE"
            elif diff <= 60:
                status = "ATRASADO"
            elif diff <= 10080:
                status = "OFFLINE"
            else:
                status = "SEM REGISTRO"
        else:
            status = "SEM REGISTRO"

        lista.append({
            "regional": regional,
            "equipamento": equipamento,
            "status": status,
            "data_hora": ultima_data
        })

# 🔥 DATAFRAME
df = pd.DataFrame(lista)

if df.empty:
    st.warning("Nenhum dado encontrado.")
    st.stop()

# 🔥 FILTRO REGIONAL
regionais = sorted(df["regional"].unique())
filtro = st.selectbox("Filtrar por regional", ["Todas"] + regionais)

if filtro != "Todas":
    df = df[df["regional"] == filtro]

# 🔥 MÉTRICAS
online = len(df[df["status"] == "ONLINE"])
atrasado = len(df[df["status"] == "ATRASADO"])
offline = len(df[df["status"] == "OFFLINE"])
sem_registro = len(df[df["status"] == "SEM REGISTRO"])
total = len(df)

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("🟢 ONLINE", online)
col2.metric("🟡 ATRASADO", atrasado)
col3.metric("🔴 OFFLINE", offline)
col4.metric("⚫ SEM REGISTRO", sem_registro)
col5.metric("📊 TOTAL", total)

# 🔥 FORMATAR DATA
df["data_hora"] = pd.to_datetime(df["data_hora"], errors="coerce")

# 🔥 ORDENAR
df = df.sort_values(by="data_hora", ascending=False)

# 🔥 EXIBIR
st.subheader("📋 Status dos Equipamentos")
st.dataframe(df, use_container_width=True)

# 🔥 RODAPÉ
if ultima_atualizacao:
    st.caption(f"Última atualização: {ultima_atualizacao}")