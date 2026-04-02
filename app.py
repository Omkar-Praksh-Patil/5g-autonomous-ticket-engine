import streamlit as st
import pandas as pd
import numpy as np
import time
import joblib
import plotly.graph_objects as go
from src.rag_engine import AdvancedRAGEngine

# ==========================================
# PAGE CONFIGURATION & CUSTOM NOC THEME
# ==========================================
st.set_page_config(page_title="Cognitive NetOps 5G", layout="wide", initial_sidebar_state="expanded")

CSS = """
<style>
    /* Global Cyber/NOC Aesthetics */
    body {
        background-color: #0b0e14;
        color: #e0e6ed;
    }
    
    /* Metrics panel glowing border */
    .metric-panel {
        background: #111823;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #1f2937;
        box-shadow: 0px 0px 15px rgba(0, 0, 0, 0.5);
    }
    
    .alert-critical {
        background-color: rgba(220, 38, 38, 0.1);
        border-left: 4px solid #dc2626;
        padding: 15px;
        margin-bottom: 20px;
        border-radius: 4px;
        animation: pulse 2s infinite;
    }
    
    .alert-normal {
        background-color: rgba(16, 185, 129, 0.1);
        border-left: 4px solid #10b981;
        padding: 15px;
        margin-bottom: 20px;
        border-radius: 4px;
    }

    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(220, 38, 38, 0); }
        100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0); }
    }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ==========================================
# CACHED RESOURCE LOADING
# ==========================================
@st.cache_resource
def load_assets():
    """Load AI Models and Vector DB exactly once."""
    print("Loading AI Models and Vectors...")
    xgb = joblib.load('models/xgb_fault_classifier.pkl')
    rf = joblib.load('models/rf_ttr_predictor.pkl')
    
    le_fault_xgb = joblib.load('models/fault_label_encoder.pkl')
    le_fault_rf = joblib.load('models/ttr_fault_encoder.pkl')
    le_priority = joblib.load('models/ttr_priority_encoder.pkl')
    
    engine = AdvancedRAGEngine()
    
    df = pd.read_csv('data/processed/master_telecom_ops.csv')
    return xgb, rf, le_fault_xgb, le_fault_rf, le_priority, engine, df

xgb_model, rf_model, le_fault_xgb, le_fault_rf, le_priority, rag_engine, master_df = load_assets()

# ==========================================
# SESSION STATE MANAGEMENT
# ==========================================
if 'sim_index' not in st.session_state:
    st.session_state.sim_index = 0
if 'is_simulating' not in st.session_state:
    st.session_state.is_simulating = False

# ==========================================
# HELPER UI FUNCTIONS
# ==========================================
def create_gauge(value, title, max_val, color):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = value,
        title = {'text': title, 'font': {'color': 'white'}},
        gauge = {
            'axis': {'range': [None, max_val]},
            'bar': {'color': color},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, max_val*0.6], 'color': "rgba(16, 185, 129, 0.2)"},
                {'range': [max_val*0.6, max_val*0.8], 'color': "rgba(245, 158, 11, 0.2)"},
                {'range': [max_val*0.8, max_val], 'color': "rgba(220, 38, 38, 0.2)"}],
        }
    ))
    fig.update_layout(height=250, margin=dict(l=20, r=20, t=50, b=20), paper_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
    return fig

# ==========================================
# SIDEBAR CONTROLS
# ==========================================
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c9/5G_logo.svg/512px-5G_logo.svg.png", width=150)
st.sidebar.title("NOC Controls")
st.sidebar.markdown("---")

vendor = st.sidebar.selectbox("Infrastructure Vendor", ["Cisco", "Juniper"])
priority_text = st.sidebar.selectbox("Ticket Severity Level", ["P1", "P2", "P3", "P4"])

st.sidebar.markdown("### Simulation Mode")
col1, col2 = st.sidebar.columns(2)
if col1.button("Start Live Stream"):
    st.session_state.is_simulating = True
if col2.button("Stop Stream"):
    st.session_state.is_simulating = False

if st.sidebar.button("Fetch Next Anomaly"):
    # Find the next row with an actual fault
    fault_idx = master_df[master_df['fault_code'] != 'NORMAL'].index
    next_idx = fault_idx[fault_idx > st.session_state.sim_index]
    if len(next_idx) > 0:
        st.session_state.sim_index = int(next_idx[0])
    else:
        st.session_state.sim_index = int(fault_idx[0]) # Loop

st.sidebar.markdown("---")
st.sidebar.markdown("*Cognitive Engine Status: ONLINE*")

# ==========================================
# DATA INGESTION
# ==========================================
# Auto-advance if simulating
if st.session_state.is_simulating:
    st.session_state.sim_index = (st.session_state.sim_index + 1) % len(master_df)
    time.sleep(1.5) # Emulate network delay
    st.rerun()

# 1. Fetch current row
current_data = master_df.iloc[st.session_state.sim_index]

# Features required for XGBoost (from phase2_modeling.py):
# ['latency_ms', 'packet_loss_pct', 'cpu_utilization_pct', 'Signal Strength (dBm)', 'Download Speed (Mbps)', 'Jitter (ms)', 'Handover Count']
xgb_cols = ['latency_ms', 'packet_loss_pct', 'cpu_utilization_pct', 'Signal Strength (dBm)', 'Download Speed (Mbps)', 'Jitter (ms)', 'Handover Count']
df_xgb = pd.DataFrame([current_data[xgb_cols]])

# ==========================================
# AI PREDICTION ENGINES
# ==========================================
# 1. Diagnostics (XGBoost Fault Prediction)
pred_encoded = xgb_model.predict(df_xgb)[0]
predicted_fault = le_fault_xgb.inverse_transform([pred_encoded])[0]

# 2. Prognostics (Random Forest TTR) (Only if fault exists)
pred_ttr = 0.0
downtime_cost = 0.0
if predicted_fault != "NORMAL":
    try:
        # TTR features: ['fault_encoded', 'priority_encoded', 'latency_ms', 'packet_loss_pct', 'cpu_utilization_pct', 'Signal Strength (dBm)']
        f_enc = le_fault_rf.transform([predicted_fault])[0]
        try:
            p_enc = le_priority.transform([priority_text])[0]
        except ValueError:
             p_enc = 0 # Default if priority text mismatches
             
        df_rf = pd.DataFrame({
            'fault_encoded': [f_enc],
            'priority_encoded': [p_enc],
            'latency_ms': [current_data['latency_ms']],
            'packet_loss_pct': [current_data['packet_loss_pct']],
            'cpu_utilization_pct': [current_data['cpu_utilization_pct']],
            'Signal Strength (dBm)': [current_data['Signal Strength (dBm)']]
        })
        pred_ttr = rf_model.predict(df_rf)[0]
        
        # Business engine: Assume $1,500/min downtime cost for SLA violation
        downtime_cost = pred_ttr * 1500
    except Exception as e:
        st.sidebar.error(f"TTR Error: {e}")

# ==========================================
# MAIN DASHBOARD UI
# ==========================================
st.title("Network Operations Center (L2 AI Assist)")
st.caption(f"Streaming Timestamp: {current_data['timestamp']} | Node: {current_data['device_id']}")

# 1. TOP ROW: Telemetry Gauges
g1, g2, g3, g4 = st.columns(4)
with g1: st.plotly_chart(create_gauge(current_data['latency_ms'], "Latency (ms)", 200, "cyan"), use_container_width=True)
with g2: st.plotly_chart(create_gauge(current_data['packet_loss_pct'], "Packet Loss (%)", 100, "red"), use_container_width=True)
with g3: st.plotly_chart(create_gauge(current_data['cpu_utilization_pct'], "CPU Load (%)", 100, "orange"), use_container_width=True)
with g4: st.plotly_chart(create_gauge(float(current_data['Signal Strength (dBm)'])*-1, "Signal (Positive dBm)", 120, "magenta"), use_container_width=True) # Flipped for visual

st.markdown("---")

# 2. MIDDLE ROW: AI Status
m1, m2 = st.columns([1, 1])

with m1:
    st.markdown("### Diagnostic AI Engine (XGBoost)")
    if predicted_fault == "NORMAL":
        st.markdown(f'<div class="alert-normal">✅ STATUS: NORMAL<br>No anomalies detected in packet flow.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="alert-critical">⚠️ CRITICAL FAULT DETECTED: {predicted_fault}<br>Investigating root cause signature...</div>', unsafe_allow_html=True)

with m2:
    st.markdown("### Prognostic AI Engine (Random Forest)")
    if predicted_fault == "NORMAL":
         st.markdown(f'<div class="alert-normal">TTR: N/A<br>Cost Implication: $0.00</div>', unsafe_allow_html=True)
    else:
         st.markdown(f'<div class="alert-critical">⏱️ Estimated Time-to-Resolution: {pred_ttr:.1f} Minutes<br>💸 Projected SLA Violation Cost: ${downtime_cost:,.2f}</div>', unsafe_allow_html=True)


# 3. BOTTOM ROW: RAG Resolver
if predicted_fault != "NORMAL":
    st.markdown("---")
    st.markdown("### Autonomous Ticket Resolution Engine (RAG)")
    st.info(f"Retrieving standard operating procedures for **{vendor}** hardware experiencing **{predicted_fault}**...")
    
    with st.spinner("Querying ChromaDB & Cross-Encoder..."):
         rag_results = rag_engine.get_troubleshooting_steps(predicted_fault, vendor=vendor)
         
    if not rag_results:
         st.warning("No resolution instructions found in Vector DB for this signature.")
    else:
         for r in rag_results:
             # Progress bar for confidence
             confidence = min(max(r['score'], 0), 1) # Normalize roughly 0-1 for display
             
             with st.expander(f"Fix Procedure -> Score: {r['score']:.2f} | Context: {r['header']}", expanded=True):
                 st.progress(confidence, text=f"Cross-Encoder Confidence Match")
                 st.markdown(r['content'])
