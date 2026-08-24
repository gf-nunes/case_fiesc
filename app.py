import streamlit as st
import requests
import json
import pandas as pd
import os

st.set_page_config(page_title="Prescriptive Maintenance System", layout="wide")

API_URL = "http://127.0.0.1:8080"

st.title("🛠️ Sistema de Manutenção Prescritiva")
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["📊 Análise do Evento", "📈 Dashboard da Base", "💬 Chat Técnico"])

DEFAULT_PAYLOAD = {
  "id": 1,
  "z_rms_velocity_in_s": 0.012,
  "z_rms_velocity_mm_s": 0.3048,
  "temperature_f": 77.0,
  "temperature_c": 25.0,
  "x_rms_velocity_in_s": 0.015,
  "x_rms_velocity_mm_s": 0.381,
  "z_peak_acceleration_g": 0.1,
  "x_peak_acceleration_g": 0.12,
  "z_peak_vel_comp_freq_hz": 60.0,
  "x_peak_vel_comp_freq_hz": 60.0,
  "z_rms_acceleration_g": 0.08,
  "x_rms_acceleration_g": 0.09,
  "z_kurtosis": 3.0,
  "x_kurtosis": 3.1,
  "z_crest_factor": 1.4,
  "x_crest_factor": 1.5,
  "z_peak_velocity_in_s": 0.018,
  "z_peak_velocity_mm_s": 0.4572,
  "x_peak_velocity_in_s": 0.02,
  "x_peak_velocity_mm_s": 0.508,
  "z_high_freq_rms_accel_g": 0.05,
  "x_high_freq_rms_accel_g": 0.06,
  "rpm": 1750.0
}

with tab1:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("1. Ingestão do Evento do Sensor")
        json_input = st.text_area(
            "Payload JSON de entrada:",
            height=320,
            value=json.dumps(DEFAULT_PAYLOAD, indent=2)
        )
        
        if st.button("Analisar Evento", type="primary"):
            try:
                payload = json.loads(json_input)
                response = requests.post(f"{API_URL}/analyze", json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    st.success("Análise Concluída com Sucesso!")
                    
                    st.markdown("### Diagnóstico & Recomendação")
                    st.write(f"**Defeito Identificado:** `{data['tipo_de_defeito']}`")
                    
                    m1, m2 = st.columns(2)
                    m1.metric("Ocorrências Históricas", data['quantidade_ocorrencias'])
                    m2.metric("Frequência FIESC", f"{data['frequencia_ocorrencias']}%")
                    
                    st.markdown("**Instruções Prescritivas (IA):**")
                    st.info(data['instrucoes_solucao'])
                else:
                    st.error(f"Erro {response.status_code}: {response.text}")
            except Exception as e:
                st.error(f"Erro de conexão: {e}")

    with col2:
        st.subheader("2. Atualização da Base de Conhecimento")
        uploaded_file = st.file_uploader("Upload do Manual Técnico (PDF)", type=["pdf"])
        fault_type_input = st.text_input("Defeito Associado (ex: cocked_rotor_2):")
        
        if st.button("Processar Documento"):
            if uploaded_file and fault_type_input:
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                data = {"fault_type": fault_type_input.strip()}
                
                try:
                    response = requests.post(f"{API_URL}/upload", files=files, data=data)
                    if response.status_code == 200:
                        st.success(f"Documento associado ao defeito '{fault_type_input}'!")
                    else:
                        st.error(f"Falha no upload: {response.text}")
                except Exception as e:
                    st.error(f"Erro de conexão: {e}")
            else:
                st.warning("Selecione um arquivo PDF e informe o tipo de defeito.")

with tab2:
    st.subheader("📈 Distribuição Histórica de Eventos e Falhas")
    csv_path = os.path.join(os.path.dirname(__file__), "data", "raw", "banner.csv")
    
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        if 'fault' in df.columns:
            fault_counts = df['fault'].value_counts().reset_index()
            fault_counts.columns = ['Tipo de Estado / Falha', 'Total de Registros']
            
            st.bar_chart(data=fault_counts, x='Tipo de Estado / Falha', y='Total de Registros')
            st.dataframe(fault_counts, use_container_width=True)
    else:
        st.info("Arquivo `banner.csv` não encontrado para exibição do gráfico.")

with tab3:
    st.subheader("💬 Assistente de Manutenção")
    st.caption("Converse com a base de manuais para tirar dúvidas sobre procedimentos.")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ex: Qual o torque recomendado para o rotor?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            st.markdown(f"Consultando manuais técnicos para: *'{prompt}'*...")