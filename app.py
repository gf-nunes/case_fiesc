import streamlit as st
import requests
import json

st.set_page_config(page_title="Prescriptive Maintenance System", layout="wide")

API_URL = "http://127.0.0.1:8080"

st.title("🛠️ Prescriptive Maintenance System")
st.markdown("---")

col1, col2 = st.columns(2)

# Payload de exemplo real contendo as colunas do banner.csv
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

with col1:
    st.subheader("1. Sensor Event Analysis")
    json_input = st.text_area(
        "Paste Sensor Event JSON:",
        height=320,
        value=json.dumps(DEFAULT_PAYLOAD, indent=2)
    )
    
    if st.button("Analyze Event", type="primary"):
        try:
            payload = json.loads(json_input)
            response = requests.post(f"{API_URL}/analyze", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                st.success("Analysis Complete!")
                
                st.markdown("### Analysis & Recommendations")
                st.write(f"**Identified Fault:** `{data['tipo_de_defeito']}`")
                
                m1, m2 = st.columns(2)
                m1.metric("Total Occurrences", data['quantidade_ocorrencias'])
                m2.metric("Frequency", f"{data['frequencia_ocorrencias']}%")
                
                st.markdown("**AI Prescriptive Instructions:**")
                st.info(data['instrucoes_solucao'])
            else:
                st.error(f"Error {response.status_code}: {response.text}")
        except json.JSONDecodeError:
            st.error("Invalid JSON format.")
        except Exception as e:
            st.error(f"Connection error: {e}")

with col2:
    st.subheader("2. Knowledge Base Update")
    uploaded_file = st.file_uploader("Upload Maintenance Manual (PDF)", type=["pdf"])
    fault_type_input = st.text_input("Associated Fault Type (e.g., cocked_rotor_2):")
    
    if st.button("Process Document"):
        if uploaded_file and fault_type_input:
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
            data = {"fault_type": fault_type_input.strip()}
            
            try:
                response = requests.post(f"{API_URL}/upload", files=files, data=data)
                if response.status_code == 200:
                    st.success(f"Document processed and linked to fault: {fault_type_input}")
                else:
                    st.error(f"Upload failed: {response.text}")
            except Exception as e:
                st.error(f"Connection error: {e}")
        else:
            st.warning("Please upload a PDF file and provide the fault type.")