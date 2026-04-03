# 5G Cognitive NetOps & Autonomous Ticket Engine 📡🤖

A production-grade, AI-powered Cognitive 5G NetOps and Autonomous Ticket Engine. This project simulates live 5G network traffic anomalies and utilizes Machine Learning (XGBoost & Random Forest) alongside an advanced local Retrieval-Augmented Generation (RAG) pipeline to automate network troubleshooting and calculate business SLA impact.

## 🚀 Key Features

*   **Predictive Fault Classification:** Implements an XGBoost model to accurately classify 5G network faults in real-time.
*   **Time-to-Resolution (TTR) Estimation:** Uses a Random Forest Regressor to predict the estimated time to resolve network anomalies.
*   **Automated Troubleshooting with RAG:** Features a robust local RAG pipeline using HuggingFace Cross-Encoder models to search through massive vendor manuals (Cisco, Juniper) and generate natural language troubleshooting steps.
*   **SLA Impact Simulation:** Dynamically calculates potential business downtime impact and categorizes priority alerts based on SLA tiers.
*   **High-Performance Dashboard:** A polished, modern Dark-Mode UI built with Streamlit to visualize the entire cognitive network operations pipeline.

## 🛠️ Tech Stack

*   **Language:** Python 3.10+
*   **Machine Learning:** `scikit-learn`, `xgboost`, `pandas`, `numpy`
*   **Generative AI / NLP:** `sentence-transformers` (Cross-Encoder Re-ranking), local RAG logic
*   **Frontend / UI:** `streamlit` (Advanced configuration with custom CSS injections)
*   **Database (Vector):** `chromadb`
*   **Environment:** Virtual environments (`venv`)

## 🏗️ Architecture

```mermaid
graph TD
    subgraph Data_Layer [Data Layer]
        A[5G Network Data] --> C[Data Fusion & Engineering]
        B[Fault Simulation] --> C
        C --> D[(Master Dataset)]
    end

    subgraph Intelligence_Layer [Intelligence Layer]
        D --> E[XGBoost Classifier]
        D --> F[Random Forest Regressor]
        G[Vendor Manuals] --> H[ChromaDB Vector Store]
        H --> I[Cross-Encoder Re-ranker]
    end

    subgraph Presentation_Layer [Presentation Layer]
        E --> J[Streamlit Dashboard]
        F --> J
        I --> J
        J --> K[SLA Impact & Automated Tickets]
    end
```

The system operates in three distinct phases:
1. **Data Engineering:** Combines raw telemetry with simulated fault signals to create a high-fidelity training set.
2. **Intelligence Layer:** Dual-model approach for prediction (What happened? How long to fix?) coupled with a RAG pipeline for actionable intelligence.
3. **Presentation Layer:** Real-time visualization and business impact quantification.

## 📂 Project Structure

```
5G Project/
│
├── data/
│   ├── raw/             # Raw network datasets (Ignored in Git)
│   └── processed/       # Engineered master telecom sets (Ignored in Git)
│
├── models/              # Pre-trained XGBoost and RF binaries
│                        # And ChromaDB Vector Storage (Ignored in Git)
│
├── src/                 # Core Python source code
│   ├── app.py                 # The main Streamlit dashboard application
│   ├── train_models.py        # ML training scripts
│   └── generate_master_data.py # Data engineering & fusion pipelines
│
├── manuals/             # Technical telecom vendor documentation (RAG sources)
│   ├── cisco_vlr_manual.md
│   └── juniper_mx_manual.md
│
├── requirements.txt     # Python dependencies
├── .gitignore           # Git ignore definitions
└── README.md            # Project documentation (You are here)
```

## ⚙️ Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Omkar-Praksh-Patil/5g-autonomous-ticket-engine.git
   cd 5g-autonomous-ticket-engine
   ```

2. **Create a virtual environment & install requirements:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Run the Data Pipeline & Train Models:**
   *Make sure you run the data generation before starting the app so you have models and datasets available.*
   ```bash
   python src/generate_master_data.py
   python src/train_models.py
   ```

4. **Launch the Dashboard:**
   ```bash
   streamlit run src/app.py
   ```

## 📜 License

This project is open-source and available under the open software license.
