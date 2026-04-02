# Cisco VLR-9000 Router Troubleshooting Guide

## Introduction
This manual provides diagnostic and troubleshooting procedures for the Cisco VLR-9000 Enterprise 5G Edge Router. 

## Hardware Overload
Target Code: `ERR-HW-OVL`

### Symptoms
The router's CPU utilization exceeds 90% and total throughput (Mbps) drops significantly below the 24-hour moving average baseline. This typically indicates a resource exhaustion event or a potential DDoS attack saturating the packet processing queue.

### Diagnostic Steps
1. SSH into the primary management console (Port 22).
2. Execute `show processes cpu history` to identify the specific processes consuming system threads.
3. Check the interface buffer levels using `show interfaces summary | include drops`. If input drops are incrementing rapidly, the hardware offload ASIC might be failing.
4. Verify if BGP route flapping is causing excessive routing table calculations via `show ip bgp summary`.

### Resolution Action Plan
1. **Immediate Action:** Restart the ingress traffic policing service using `clear qos queue-manager`.
2. **Traffic Shedding:** Apply the emergency rate-limit ACL (ACL-999) to drop non-essential UDP flood traffic until CPU normalizes. `configure terminal; interface gigabitethernet 0/1; ip access-group 999 in`.
3. **If unresolved:** Failover to the redundant chassis using the `redundancy force-switchover` command.

## Signal Degradation
Target Code: `ERR-5G-SIG`

### Symptoms
Continuous high latency (round-trip times > 100ms) combined with packet loss exceeding 2.0% over multiple polling cycles. This implies RF interference or poor fiber cross-connect sealing.

### Diagnostic Steps
1. Run `show cellular 0 radio` to check RSSI and RSRP metrics.
2. If RSRP is below -105 dBm, suspect physical antenna alignment issues or weather interference.
3. Check optical transceiver light levels via `show interfaces transceiver detail`. Tx/Rx power should be within +/- 5 dBm of the baseline rating.

### Resolution Action Plan
1. Reset the cellular modem module via `test cellular 0 modem-reset`. Let the module acquire a new IPSec tunnel.
2. If using optical backhaul, clean the OM4 fiber connectors and re-seat the SFP+ modules.
3. Escalate to the Tier 2 RF Field Engineering team if RSSI does not stabilize within 5 minutes.

## Link Failure
Target Code: `ERR-LNK-FAIL`

### Symptoms
Total loss of connectivity. Packet loss is 100% or ICMP monitoring scripts return timeout/null values.

### Diagnostic Steps
1. Check interface status with `show ip interface brief`. Look for interfaces marked as 'down/down'.
2. Review system logs using `show logging | include LINK-3-UPDOWN` to identify the exact timestamp of the link drop.
3. Ping the upstream ISP gateway.

### Resolution Action Plan
1. Verify physical cabling and power supply to the switch port.
2. Administratively restart the interface: `configure terminal; interface gigabitethernet 0/0; shutdown; no shutdown`.
3. If link remains 'down/down', dispatch L1 technician to verify physical fiber integrity (OTDR test).
