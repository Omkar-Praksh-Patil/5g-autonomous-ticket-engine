import pandas as pd
import numpy as np
import os

# Set relative path for safety
cwd = os.getcwd()

print("Loading datasets...")
telemetry = pd.read_csv("data/raw/5g_network_data.csv")
ticket = pd.read_csv("data/raw/incident_event_log.csv")

# Clean & Setup
telemetry['Timestamp'] = pd.to_datetime(telemetry['Timestamp'])
ticket['opened_at'] = pd.to_datetime(ticket['opened_at'], errors='coerce', dayfirst=True)
ticket['resolved_at'] = pd.to_datetime(ticket['resolved_at'], errors='coerce', dayfirst=True)

telemetry = telemetry.rename(columns={'Timestamp': 'timestamp', 'Ping to Google (ms)': 'latency_ms'})
ticket = ticket.rename(columns={'number': 'incident_id'})

# Assign Device IDs (matching your notebook logic)
devices = ['RT-5G-101', 'RT-5G-102', 'RT-5G-103']
np.random.seed(42) 
telemetry['device_id'] = np.random.choice(devices, size=len(telemetry))
ticket['device_id'] = np.random.choice(devices, size=len(ticket))

# Inject Metrics
telemetry['packet_loss_pct'] = (telemetry['latency_ms'] / 40) + np.random.uniform(0, 2, size=len(telemetry))
telemetry['cpu_utilization_pct'] = np.random.uniform(20, 95, size=len(telemetry))

# Add Spikes (5%) to simulate faults
spike_indices = telemetry.sample(frac=0.05).index
telemetry.loc[spike_indices, 'latency_ms'] = np.random.uniform(110, 250, size=len(spike_indices))
telemetry['packet_loss_pct'] = (telemetry['latency_ms'] / 40) + np.random.uniform(0, 2, size=len(telemetry))

# Fault Detection Logic
def identify_fault(row):
    if row['latency_ms'] > 100 and row['packet_loss_pct'] > 2:
        return 'FAULT_001'
    elif row['cpu_utilization_pct'] > 90:
        return 'FAULT_002'
    elif row['Signal Strength (dBm)'] < -110:
        return 'FAULT_003'
    else:
        return 'NORMAL'

telemetry['fault_code'] = telemetry.apply(identify_fault, axis=1)

# Merge (The fix happens here)
telemetry = telemetry.sort_values('timestamp')
ticket = ticket.sort_values('opened_at')

master_df = pd.merge_asof(
    telemetry, 
    ticket[['opened_at', 'resolved_at', 'incident_id', 'incident_state', 'priority', 'device_id']], 
    left_on='timestamp', 
    right_on='opened_at', 
    by='device_id', 
    direction='backward'
)

# TTR & NaNs
master_df['ttr_minutes'] = (master_df['resolved_at'] - master_df['opened_at']).dt.total_seconds() / 60
master_df['incident_id'] = master_df['incident_id'].fillna('NO_TICKET')
master_df['incident_state'] = master_df['incident_state'].fillna('Healthy')
master_df['ttr_minutes'] = master_df['ttr_minutes'].fillna(0)

# Final export
master_df.to_csv("data/processed/master_telecom_ops.csv", index=False)
print(f"SUCCESS: master_telecom_ops.csv has been created with {len(master_df)} rows.")
