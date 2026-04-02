# MEMORANDUM
**TO:** Junior Data/Network Engineer
**FROM:** Senior Engineering Manager
**SUBJECT:** Project Requirements Document (PRD) - Cognitive 5G NetOps & Autonomous Ticket Engine
**DATE:** March 16, 2026

Listen up. You're an ECE fresher, which means you understand the physics of networks, but building a data-driven, scalable AI pipeline from scratch is entirely different. We do not write spaghetti code on my team. We plan, we architect, and only then do we execute. 

You are building the "Cognitive 5G NetOps & Autonomous Ticket Engine." As requested, I am issuing the architectural blueprint. I am not giving you executable Python code. You will build the logic yourself, understand the failure points, and prove you can operate as a full-stack data/network engineer.

Below is the definitive Project Requirements Document (PRD). Review it thoroughly before you touch your IDE.

---

## 1. System Architecture Flow

Data does not magically turn into insights; it flows through a strict pipeline. Here is exactly how your system will move data from raw ingestion to the final user interface:

*   **Layer 1: Data Engineering & Fusion (Pandas)**
    You will download two real datasets from Kaggle: a '5G QoS Telemetry' dataset and an 'ITSM ServiceNow Incident Log' dataset. You will clean anomalies, handle missing values, and standardize timestamps. The critical step is using a merge-and-inject strategy: mapping telemetry spikes to the IT incidents using logical rules, and merging them into one master `master_telecom_ops.csv` file.
*   **Layer 2: Diagnostic Machine Learning (XGBoost)**
    The fused telemetry data (latency, packet loss, etc.) is fed into an XGBoost classifier. This model acts as your proactive diagnostic engine. It will output a prediction: Is the hardware currently healthy, or are we facing a specific fault code?
*   **Layer 3: Prognostic Machine Learning (Random Forest)**
    Once a fault is detected, the Random Forest model takes over. It ingests the predicted fault code alongside historical ticket attributes (e.g., ticket priority, time of day, hardware type) to forecast the **Time-To-Resolution (TTR)**. This tells the business how long the network will be degraded.
*   **Layer 4: Knowledge Retrieval (RAG via Vector DB)**
    We don't just want to predict failures; we want to solve them. You will ingest PDF router manuals (Cisco/Juniper) and historical resolution notes. After chunking the text, you will use a local embedding model to store these manuals in a Vector Database. When a fault is predicted, the system queries the Vector DB with the fault context to extract specific, automated troubleshooting steps.
*   **Layer 5: Presentation Engine (Streamlit)**
    The final output is a single-pane-of-glass UI for L1/L2 Network Engineers. It will display live telemetry charts, highlight active hardware alerts from XGBoost, show the TTR from Random Forest, and present the exact router manual steps retrieved by the RAG system.

---

## 2. Real Kaggle Dataset Mapping & Fault Injection

You are mimicking an enterprise environment using real Kaggle data. Extract, clean, and map the following specific columns from your downloaded datasets. 

**Dataset A: 5G Telemetry Log Requirements**
*   `device_id` (String): The unique identifier for the cell tower or router (e.g., `RT-5G-104`).
*   `timestamp` (Datetime): Granular time of the observation.
*   `latency_ms` (Float): Average round-trip time in milliseconds.
*   `packet_loss_pct` (Float): Percentage of dropped packets.
*   `throughput_mbps` (Float): Total data transfer rate.
*   `cpu_utilization_pct` (Float): Processing load on the network hardware.

**Dataset B: ServiceNow Incident Log Requirements**
*   `incident_id` (String): Unique IT ticket identifier (e.g., `INC001923`).
*   `device_id` (String): Foreign key to the telemetry dataset.
*   `created_at` (Datetime): When the ticket was opened.
*   `resolved_at` (Datetime): When the ticket was closed (used to calculate historical TTR).
*   `fault_code` (String): Categorized issue code.
*   `resolution_notes` (Text): The engineer's manual log of how the issue was fixed.

**"Fault Code" Mapping & Injection Logic:**
You will write logic to map telemetry spikes to known IT incidents and inject these labels into your master dataset for your ML models based on network behavior. Implement these exact plain-English mapping rules:
*   **Rule 1: Signal Degradation (`ERR-5G-SIG`)** 
    *   *Logic:* IF `latency_ms` > 100ms AND `packet_loss_pct` > 2.0% for 3 consecutive timestamps.
*   **Rule 2: Hardware Overload (`ERR-HW-OVL`)** 
    *   *Logic:* IF `cpu_utilization_pct` > 90% AND `throughput_mbps` drops by 50% compared to its 24-hour baseline.
*   **Rule 3: Total Link Failure (`ERR-LNK-FAIL`)**
    *   *Logic:* IF `packet_loss_pct` == 100% OR `latency_ms` registers as null/timeout.

---

## 3. Tech Stack Breakdown

Do not reinvent the wheel, but do not bloat the project. Use these specific open-source libraries:

*   **Phase 1: Data Preparation & Fusion**
    *   `pandas` (Data manipulation, time-series alignment)
    *   `numpy` (Numerical operations, threshold calculations)
*   **Phase 2: Machine Learning Prediction**
    *   `xgboost` (For the core fault classification model)
    *   `scikit-learn` (For Random Forest TTR prediction, train/test splits, and evaluation metrics like F1-Score/RMSE)
    *   `joblib` (For serializing and saving the trained model binaries)
*   **Phase 3: Local RAG Pipeline**
    *   `sentence-transformers` (To generate local embeddings without paying API fees)
    *   `chromadb` or `faiss-cpu` (Lightweight, local vector databases to hold router manuals)
    *   `langchain` or `llama-index` (To orchestrate the chunking, embedding, and retrieval steps)
*   **Phase 4: Dashboard UI**
    *   `streamlit` (Fast web app deployment)
    *   `plotly` (For interactive network graphs—looks more professional than matplotlib)

---

## 4. Fresher Sprint Plan (Divide & Conquer)

You are constrained to 5-7 hours of coding a day. Do not attempt to build the UI before the data is clean. Follow this 4-phase sprint structure exactly:

**Phase 1: Data Engineering & Fusion (Days 1-3)**
*   **Objective:** Clean real Kaggle datasets, map telemetry anomalies to IT incidents, and merge them into a single master analytical dataset.
*   **Action Items:** Download the two Kaggle CSVs. Load them via Pandas, drop nulls gracefully, align timestamps using `merge_asof()`, apply the fault injection mapping logic, and export the final `master_telecom_ops.csv`.

**Phase 2: Predictive Modeling (Days 4-7)**
*   **Objective:** Train, test, and persist the ML engines.
*   **Action Items:** Perform a time-aware Train/Test split. Train XGBoost on metrics to predict `fault_code`. Train Random Forest to predict time difference between `created_at` and `resolved_at`. Save both models as `.pkl` files.

**Phase 3: The RAG Engine Setup (Days 8-11)**
*   **Objective:** Build the document retrieval system for network manuals.
*   **Action Items:** Parse dummy PDF/Text router manuals. Split text into 500-word chunks. Generate embeddings and store them in ChromaDB. Write a Python function that takes a `fault_code` string and returns the top 3 relevant troubleshooting paragraphs.

**Phase 4: Dashboard Integration (Days 12-14)**
*   **Objective:** Tie everything together in Streamlit.
*   **Action Items:** Build a sidebar for user inputs. Wire the loaded ML models to make live predictions. Connect the RAG function to output text based on XGBoost's prediction. Polish the graphs.

---

## 5. Expected Bottlenecks (Do Not Make These Mistakes)

I have seen junior engineers fail at the exact same integration points. Pay attention to these three core bottlenecks:

1.  **Pandas Time-Series Merging Errors**
    *   **The Trap:** Telemetry is continuous (e.g., recorded every minute), while incident tickets are sparse (recorded only when something breaks). Trying to do a standard SQL-style `pd.merge()` on timestamps will wipe out your data or create millions of null rows.
    *   **The Fix:** You must use `pandas.merge_asof()`. This allows you to match a ticket to the *nearest preceding* telemetry timestamp, rather than requiring an exact match.
2.  **Streamlit State Wipeouts & Memory Spikes**
    *   **The Trap:** Streamlit runs the entire script from top to bottom every time a user clicks a button or moves a slider. If you don't secure your models, it will reload your heavy XGBoost binary and Vector DB into memory over and over until the app crashes.
    *   **The Fix:** Use the `@st.cache_resource` decorator immediately above your model-loading and DB-connection functions. This ensures they are only bound to memory once upon startup.
3.  **RAG Context Dilution (Garbage In, Garbage Out)**
    *   **The Trap:** If you dump entire 200-page router manuals into the Vector DB without strategy, querying "latency issue" might return the glossary index page instead of the troubleshooting steps. 
    *   **The Fix:** Implement smart metadata tagging. When chunking the text, attach metadata like `{"device": "Cisco", "error_type": "latency"}`. When your app searches the Vector DB, apply a metadata pre-filter so it only runs the semantic search against chunks relevant to the specific hardware.

End of memo. Acknowledge receipt of this document and begin Phase 1 immediately. Let me know if you need to review the logic, but remember, the Python code is on you.
