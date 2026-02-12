"""
REALITY ENGINE ANALYZER - WEB INTERFACE
Interfaz gráfica para validar sesiones de hipnosis.
Ejecutar con: streamlit run src/analysis/dashboard.py
"""

import streamlit as st
import os
import sys
import shutil
import time

# Add project root
sys.path.append(os.getcwd())

from src.analysis.core import analyze_session
from src.analysis.pdf_gen import convert_report_to_pdf

st.set_page_config(
    page_title="Reality Engine Analyzer",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("👁️ Reality Engine Analyzer")
st.markdown("### Escáner de Validación Neuroacústica")

st.sidebar.header("Control Panel")
uploaded_file = st.sidebar.file_uploader("Cargar Sesión (WAV)", type=["wav"])

if uploaded_file is not None:
    # Save temp
    os.makedirs("temp_uploads", exist_ok=True)
    file_path = f"temp_uploads/{uploaded_file.name}"
    
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
        
    st.sidebar.success(f"Archivo cargado: {uploaded_file.name}")
    
    if st.sidebar.button("EJECUTAR ANÁLISIS"):
        with st.spinner("Escaneando frecuencias, geometría temporal y bioacústica..."):
            # Run Analysis
            output_dir = f"analysis_output/{int(time.time())}"
            os.makedirs(output_dir, exist_ok=True)
            
            # Redirect stdout to capture logs? 
            # Ideally core returns struct. 
            # For now core prints to stdout and writes report.md
            
            # We call the core function directly
            # Note: analyze_session prints to stdout.
            
            try:
                # Mock results collection by parsing report or hijacking core return?
                # Let's modify core to return results or just read the report.md it generates.
                # Actually core.py analyze_session returns None but generates report.md.
                # We'll rely on reading report.md
                
                # We need to hack core to accept output_dir or pass it
                # analyze_session(file_path, output_dir) - Wait, did I add output_dir arg?
                # Yes: def analyze_session(file_path: str, output_dir: str = "analysis_output"):
                
                analyze_session(file_path, output_dir=output_dir)
                
                # PDF Verification
                with open(f"{output_dir}/report.md", "r") as f:
                    report_md = f.read()
                    
                pdf_path = convert_report_to_pdf(report_md, output_dir)
                st.session_state['latest_pdf'] = pdf_path
                st.session_state['latest_report_md'] = report_md
                st.session_state['latest_output_dir'] = output_dir
                
                st.success("Análisis Completado")
                
                # Display Results
                report_path = f"{output_dir}/report.md"
                spec_path = f"{output_dir}/spectrogram.png"
                hard_path = f"{output_dir}/hardware_comparison.png"
                
                # Layout
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    if os.path.exists(report_path):
                        with open(report_path, "r") as f:
                            report_md = f.read()
                        st.markdown(report_md)
                        
                        if "OPTIMAL" in report_md:
                            st.balloons()
                        elif "INCOMPLETE" in report_md:
                            st.warning("Sesión Incompleta")
                        else:
                            st.error("Sesión Inefectiva")
                            
                    # PDF Button
                    if 'latest_pdf' in st.session_state and os.path.exists(st.session_state['latest_pdf']):
                         with open(st.session_state['latest_pdf'], "rb") as pdf_file:
                             st.download_button(
                                 label="📄 Descargar Reporte PDF",
                                 data=pdf_file,
                                 file_name="reality_analysis_report.pdf",
                                 mime="application/pdf"
                             )
                            
                with col2:
                    if os.path.exists(spec_path):
                        st.image(spec_path, caption="Espectrograma 3D", use_container_width=True)
                    if os.path.exists(hard_path):
                        st.image(hard_path, caption="Respuesta Transitoria (Pineal Sim)", use_container_width=True)
                        
            except Exception as e:
                st.error(f"Error Crítico: {e}")
                st.exception(e)

else:
    st.info("👈 Sube un archivo WAV en el panel lateral para comenzar.")
    
    st.markdown("""
    #### Módulos de Verificación:
    1. **Espectral**: Solfeggio (528/888/963 Hz), Binaural Beats.
    2. **Temporal**: Proporción Áurea (Phi 0.618), Fibonacci.
    3. **Voz**: Frecuencia Fundamental, LPF 5kHz, Sidechain.
    4. **Hardware**: Simulación de Drivers Planar vs Dinámicos.
    """)

# Cleanup footer
st.markdown("---")
st.caption("Reality Engine v1.0 | Google Deepmind Agentic Architecture")
