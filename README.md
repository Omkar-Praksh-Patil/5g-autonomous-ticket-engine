# Cognitive 5G NetOps & Autonomous Ticket Engine 📡

![Streamlit](https://img.shields.io/badge/Streamlit-1.35.0-FF4B4B.svg?style=for-the-badge&logo=Streamlit&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-XGBoost%20%7C%20Random%20Forest-1E88E5.svg?style=for-the-badge)
![RAG](https://img.shields.io/badge/RAG-ChromaDB%20%7C%20Sentence--Transformers-4CAF50.svg?style=for-the-badge)

<br>
<img src="assets/dashboard_preview.png" alt="Streamlit NOC Dashboard" width="100%">
<br>
A production-grade, end-to-end Machine Learning and Retrieval-Augmented Generation (RAG) pipeline designed to act as an Autonomous Network Operations Center (NOC) Level 2 Engineer for 5G infrastructure.

## 🌟 Executive Summary
Modern telecom networks generate massive amounts of telemetry data. When a router or cell tower fails, Tier 1 engineers waste critical Time-To-Resolution (TTR) manually diagnosing the failure and hunting down the correct Cisco or Juniper manual to resolve the fault. 

This project solves that by unifying **Predictive AI** and **Generative/Retrieval AI** into a single autonomous engine.

1. **Diagnostic Diagnostics**: Uses **XGBoost** to ingest live network telemetry (latency, packet loss, CPU utilization) and accurately predict hardware fault signatures in real-time.
2. **Prognostics & Business Value**: Utilizes a **Random Forest Regressor** to estimate the Time-to-Resolution (TTR) and calculate the projected SLA violation cost of the downtime.
3. **Autonomous Resolution**: Implements a highly advanced **Two-Stage RAG Pipeline** (via ChromaDB and a Cross-Encoder) to automatically retrieve the exact fixing procedures from proprietary hardware manuals without hallucinations.

---

## 🛠️ System Architecture

### 1. Data Engineering Pipeline (`src/data_pipeline.py`)
Cleans, normalizes, and fuses two disparate real-world datasets using Pandas `merge_asof()` to align timestamped router telemetry directly with historical IT service tickets.

### 2. Predictive Models (`src/train_models.py`)
- **XGBoost Classifier**: Trained to predict strictly classified anomalies (`ERR-HW-OVL`, `ERR-5G-SIG`, `ERR-LNK-FAIL`) with calculated sample weights to handle class imbalance.
- **Random Forest Regressor**: Extracts historical TTR from service tickets and correlates it with ticket priority and hardware telemetry to forecast resolution times.

### 3. Production RAG Engine (`src/rag_engine.py`)
Built for Enterprise Security (100% Local Execution):
- **Semantic Chunking**: Employs `MarkdownHeaderTextSplitter` to keep technical resolution steps grouped logically.
- **Vector Storage**: Uses robust **ChromaDB** to store vector embeddings locally.
- **Cross-Encoder Re-Ranking**: Uses an advanced two-stage retrieval. It first conducts a fast similarity search using `all-MiniLM-L6-v2`, then uses `ms-marco-MiniLM-L-6-v2` as a Cross-Encoder to guarantee the highest accuracy for the retrieved networking commands.

### 4. Interactive Simulation Dashboard (`app.py`)
A comprehensive "dark-mode" NOC experience built in Streamlit.
- Features a **"Live Data Simulator"** that iteratively streams the dataset into the UI.
- Dynamically updates Plotly telemetry gauges, AI diagnostics, and autonomous RAG instructions dynamically.

---

## 📁 Directory Structure
```text
5G-NetOps-Engine/
├── data/                       # Datasets
│   ├── raw/                    # Original Kaggle datasets
│   └── processed/              # Fused ML-ready telemetry data
├── models/                     # Serialized ML weight & encoders (.pkl)
├── src/                        # Core backend codebase
│   ├── data_pipeline.py        # Data fusion logic
│   ├── train_models.py         # Sci-kit / XGBoost training
│   └── rag_engine.py           # Two-stage local vector retrieval
├── manuals/                    # Raw text/markdown router manuals for RAG
├── chroma_db/                  # Persistent Vector Database directory
├── notebooks/                  # EDA and initial data discovery
├── assets/                     # Media and visualizations
├── app.py                      # Main Streamlit application
└── requirements.txt            # Python dependencies
```

## 🚀 Quick Start / Run Locally

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/5g-netops-engine.git
   cd 5g-netops-engine
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the NOC Dashboard**:
   ```bash
   streamlit run app.py
   ```
   *(The application will automatically spawn a local web server at `http://localhost:8501`)*

> **Note on Machine Learning Models:** 
> The initial run may take ~30 seconds as the `SentenceTransformers` library downloads the embedding and Cross-Encoder weights locally (approx 150mb). Subsequent runs will be instantaneous due to `@st.cache_resource` memory caching.
