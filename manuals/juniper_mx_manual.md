# Juniper MX-5G Series Operations Manual

## Introduction
This documentation covers the Junos OS procedures for diagnosing and mitigating operational issues on the MX-5G Series Edge Nodes.

## Hardware Overload
Target Code: `ERR-HW-OVL`

### Symptoms
Routing Engine (RE) CPU spikes above 90% and there is a massive drop in throughput bandwidth. This is generally indicative of a routing loop or control plane DDoS state.

### Diagnostic Steps
1. Access the CLI using SSH.
2. Run `show system processes extensive` to find the PIDs holding the highest CPU cycles (often rpd - Routing Protocol Daemon).
3. Validate if interface queues are full using `show interfaces queue ge-0/0/0`.
4. Inspect DDoS protection violations with `show ddos-protection statistics`.

### Resolution Action Plan
1. **Immediate Step:** If rpd is hung, gracefully restart the routing process using `restart routing gracefully`.
2. **Control Plane Protection:** Ensure the loopback filter is correctly discarding illegal management traffic. Run `set firewall family inet filter protect-loopback term drop-bad from address 0.0.0.0/0`.
3. If primary RE remains overloaded, issue `request chassis routing-engine master switch` to engage the backup RE.

## Signal Degradation
Target Code: `ERR-5G-SIG`

### Symptoms
Sustained latency above 100ms and >2.0% packet loss. Can be caused by bad SFP optics, dirty fiber, or degraded upstream micro-wave links.

### Diagnostic Steps
1. Run `show interfaces diagnostics optics` to measure current receive (Rx) and transmit (Tx) power.
2. Check for interface frame errors with `show interfaces ge-0/0/1 extensive | match errors`.
3. Verify the BFD (Bidirectional Forwarding Detection) session stability using `show bfd session`.

### Resolution Action Plan
1. Clear interface statistics to monitor if errors are actively incrementing: `clear interfaces statistics ge-0/0/1`.
2. Bounce the BFD session if it's stuck in an INIT state.
3. If optics indicate low power (Rx < -20dBm), schedule a replacement of the QSFP28 module and clean the fiber patch cables during the next maintenance window.

## Link Failure
Target Code: `ERR-LNK-FAIL`

### Symptoms
Port status is down. 100% packet drop. Network isolation.

### Diagnostic Steps
1. View the port physical state via `show interfaces terse | match down`.
2. Search for link-down SNMP traps in the message log using `show log messages | match "SNMP_TRAP_LINK_DOWN" | last 20`.
3. Verify if spanning tree has blocked the port to prevent loops: `show spanning-tree interface`.

### Resolution Action Plan
1. Bounce the interface: `deactivate interfaces ge-0/0/0` followed by `commit`, and then `activate interfaces ge-0/0/0` and `commit`.
2. Check with the upstream carrier for any reported cut-fiber events or maintenance in the area.
3. If STP blocked the port, investigate the network topology for accidental bridging loops.
