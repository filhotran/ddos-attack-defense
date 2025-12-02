# SYN Flood Attack & Defense Simulation

A comprehensive educational demonstration of SYN flood DDoS attacks and defense mechanisms using Mininet virtual network testbed.

## Overview

This project demonstrates:
- **SYN Flood Attack**: Exploits TCP three-way handshake by sending floods of SYN packets with spoofed source IPs
- **Defense Mechanisms**: Three essential countermeasures to protect against SYN floods
- **Virtual Testbed**: Safe, isolated network environment for experimentation

## Project Structure

```
.
├── syn_flood.py           # SYN flood attack tool (Scapy-based packet crafting)
├── firewall_rules.py      # Defense mechanisms (SYN cookies, rate limiting, connection limits)
├── run_simulation.py      # Main orchestrator (4-phase demonstration)
└── README.md              # This file
```

## How SYN Flood Works

### Normal TCP Handshake
```
Client          Server
  |              |
  |--SYN-------->|  (1)
  |<--SYN-ACK----|  (2) Server allocates resources
  |--ACK-------->|  (3)
  |  CONNECTED   |
```

### SYN Flood Attack
```
Attacker        Server
  |              |
  |--SYN(fake)-->|  (spoofed source IP)
  |--SYN(fake)-->|  (spoofed source IP)
  |--SYN(fake)-->|  (spoofed source IP)
  |   [hundreds of these]
  |              | Server allocates resources for each
  |  (never sends ACK!)
  |              | Half-open connections fill backlog
  |              | Legitimate clients BLOCKED
```

**Key Point**: Attacker never completes handshake (never sends ACK). Server holds open connection slots waiting for response that never comes.

## Defense Mechanisms

### Defense 1: SYN Cookies
Encodes connection state in TCP sequence number. Server doesn't allocate full resources until ACK is received.

```bash
sysctl -w net.ipv4.tcp_syncookies=1
```

**Effectiveness**: Prevents resource exhaustion during attack

### Defense 2: Rate Limiting
Uses iptables to limit incoming SYN packet rate. Excess packets beyond threshold are dropped.

```bash
iptables -N SYN_FLOOD
iptables -A SYN_FLOOD -m limit --limit 25/second --limit-burst 50 -j RETURN
iptables -A SYN_FLOOD -j DROP
iptables -I INPUT -p tcp --syn -j SYN_FLOOD
```

**Effectiveness**: Slows attacker's ability to flood packets

### Defense 3: Connection Limiting
Limits concurrent connections per source IP. Prevents single attacker from monopolizing all connection slots.

```bash
iptables -A INPUT -p tcp --syn -m connlimit --connlimit-above 20 -j DROP
```

**Effectiveness**: Leaves room for legitimate clients

## Network Topology

```
        Attacker (10.0.0.1)
              |
              |
          [SWITCH s1]
             / \
            /   \
           /     \
    Victim        Client
  (10.0.0.2)    (10.0.0.3)
```

- **Attacker**: Sends SYN flood packets
- **Victim**: Web server under attack (port 80)
- **Client**: Tests server connectivity during attack

## Requirements

### For Full Simulation
- Linux system (Ubuntu/Debian recommended)
- Python 3.7+
- Mininet: `sudo apt-get install mininet`
- Scapy: `pip install scapy`
- Root/sudo privileges (for network operations)

### Quick Check
```bash
# Verify Mininet is installed
sudo mn --test pingall

# Verify Scapy is installed
python3 -c "from scapy.all import IP, TCP; print('Scapy OK')"
```

## Usage

### Full Demonstration (All 4 Phases)
Runs the complete attack/defense simulation:

```bash
sudo python run_simulation.py --mode full
```

**What happens:**
1. **Phase 1**: Network setup, start web server, test connectivity
2. **Phase 2**: Launch SYN flood attack WITHOUT defenses → server unresponsive
3. **Phase 3**: Apply defenses (SYN cookies, rate limiting, connection limits)
4. **Phase 4**: Launch same SYN flood attack WITH defenses → server survives

**Expected Output:**
- Phase 2: High SYN_RECV count (200+), server doesn't respond to client curl
- Phase 4: Low SYN_RECV count (<10), server responds normally

### Interactive CLI Mode
Start Mininet and manually test attacks/defenses:

```bash
sudo python run_simulation.py --mode cli
```

**Example commands in CLI:**
```bash
# On victim host
victim python3 -m http.server 80 &

# From client host (test connectivity)
client curl http://10.0.0.2/

# From attacker host (launch attack)
attacker sudo python3 syn_flood.py -t 10.0.0.2 -p 80 -c 500
```

### Attack Tool (Standalone)
Use the SYN flood tool independently:

```bash
# Syntax
sudo python syn_flood.py -t <target_ip> -p <port> -c <count>

# Example: Send 1000 SYN packets to 10.0.0.2:80
sudo python syn_flood.py -t 10.0.0.2 -p 80 -c 1000

# With delay between packets
sudo python syn_flood.py -t 10.0.0.2 -p 80 -c 500 -d 0.01

# Quiet mode (no progress output)
sudo python syn_flood.py -t 10.0.0.2 -p 80 -c 500 -q
```

## Monitoring During Attack

### Check half-open connections
```bash
# In Mininet victim host
netstat -an | grep SYN_RECV | wc -l
```

**Without defenses**: 200+ (attack successful)
**With defenses**: <10 (defenses working)

### Check established connections
```bash
netstat -an | grep ESTABLISHED | wc -l
```

### View iptables rules in effect
```bash
iptables -L -n -v
```

## Expected Results

### Without Defenses (Phase 2)
```
[✓] Sent 300 packets (445 pps)
*** Checking server status:
    [1s] SYN_RECV=150, ESTABLISHED=0
    [2s] SYN_RECV=200, ESTABLISHED=0
    [3s] SYN_RECV=250, ESTABLISHED=0
*** Server NOT responding - Attack successful!
```

### With Defenses (Phase 4)
```
[✓] Sent 300 packets (440 pps)
*** Checking server status:
    [1s] SYN_RECV=5, ESTABLISHED=2
    [2s] SYN_RECV=3, ESTABLISHED=2
    [3s] SYN_RECV=1, ESTABLISHED=2
*** Server IS responding - Defenses are effective!
```

## Key Insights

### Why This Attack Works
- TCP allocates resources BEFORE receiving ACK
- Attacker exploits this by never sending ACK
- Server's backlog fills with half-open connections
- Legitimate clients can't establish new connections

### Why Defenses Work Together
1. **SYN Cookies**: Don't allocate resources → limits impact
2. **Rate Limiting**: Drop excess packets → slows attacker
3. **Connection Limiting**: Per-IP cap → fairness for legitimate users

**No single defense is perfect** - layered approach provides resilience.

### Real-World Context
- ISPs and cloud providers use these exact defenses
- SYN cookies enabled by default on modern Linux
- Public-facing servers typically have rate limiting
- Network infrastructure (routers, firewalls) also participate in defense

## Educational Value

This project teaches:
- **Networking**: TCP handshake, protocol vulnerabilities
- **Security**: DDoS attacks, defense mechanisms
- **Linux Systems**: iptables, sysctl configuration
- **Python**: Packet crafting with Scapy, network programming
- **Testing**: Virtual network testbeds for safe experimentation

## Disclaimer

⚠️ **EDUCATIONAL PURPOSES ONLY**

This code is designed for learning about network security in controlled environments. Unauthorized access to computer systems is illegal. 

- Only use on systems you own or have explicit written permission to test
- Only use in isolated networks or authorized test environments
- Unauthorized DDoS attacks violate laws in virtually all jurisdictions

## References

- [RFC 793 - TCP Protocol Specification](https://tools.ietf.org/html/rfc793)
- [Mininet Documentation](http://mininet.org/)
- [Scapy Documentation](https://scapy.readthedocs.io/)
- [Linux iptables Manual](https://linux.die.net/man/8/iptables)
- [SYN Cookies - RFC 4987](https://tools.ietf.org/html/rfc4987)

## License

Educational material - Use for learning purposes only.

## Authors

CMPE 177 - Computer Networks Project
San Jose State University
