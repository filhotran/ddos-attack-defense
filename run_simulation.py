#!/usr/bin/env python3
"""
SYN Flood Attack & Defense Simulation

Orchestrates a complete demonstration of SYN flood attacks and defenses
using Mininet virtual network testbed.

4-Phase Demo:
1. Setup: Create network, start web server
2. Attack (Undefended): Send SYN flood, show server response fails
3. Apply Defenses: Enable SYN cookies, rate limiting, connection limits
4. Attack (Defended): Send same flood, show server survives

Usage:
    sudo python run_simulation.py --mode full
    sudo python run_simulation.py --mode cli
"""

import argparse
import os
import sys
import time

# Mininet imports (loaded dynamically)
Mininet = None
Controller = None
OVSKernelSwitch = None
CLI = None
setLogLevel = None
info = None

# Import defense mechanisms
from firewall_rules import apply_defenses, clear_defenses


def check_root():
    """Verify root/sudo privileges."""
    if os.geteuid() != 0:
        print("Error: Root privileges required")
        print("Run with: sudo python run_simulation.py")
        sys.exit(1)


def load_mininet():
    """Load Mininet modules dynamically."""
    global Mininet, Controller, OVSKernelSwitch, CLI, setLogLevel, info
    try:
        from mininet.net import Mininet as _Mininet
        from mininet.node import Controller as _Controller, OVSKernelSwitch as _OVSKernelSwitch
        from mininet.cli import CLI as _CLI
        from mininet.log import setLogLevel as _setLogLevel, info as _info
        
        Mininet = _Mininet
        Controller = _Controller
        OVSKernelSwitch = _OVSKernelSwitch
        CLI = _CLI
        setLogLevel = _setLogLevel
        info = _info
    except ImportError:
        print("Error: Mininet not installed")
        print("Install: sudo apt-get install mininet")
        sys.exit(1)


def create_network():
    """Create Mininet topology: attacker, victim, client on same switch."""
    info('*** Creating network topology\n')
    net = Mininet(controller=Controller, switch=OVSKernelSwitch)
    
    info('*** Adding controller\n')
    net.addController('c0')
    
    info('*** Adding switch\n')
    s1 = net.addSwitch('s1')
    
    info('*** Adding hosts\n')
    attacker = net.addHost('attacker', ip='10.0.0.1/24')
    victim = net.addHost('victim', ip='10.0.0.2/24')
    client = net.addHost('client', ip='10.0.0.3/24')
    
    info('*** Creating links\n')
    net.addLink(attacker, s1)
    net.addLink(victim, s1)
    net.addLink(client, s1)
    
    return net


def start_web_server(victim):
    """Start simple HTTP server on victim host (port 80)."""
    info('[*] Starting web server on victim\n')
    victim.cmd('python3 -m http.server 80 > /dev/null 2>&1 &')
    time.sleep(1)


def check_server(client, target_ip='10.0.0.2'):
    """Test if server is responding to HTTP requests."""
    result = client.cmd('curl -s -o /dev/null -w "%{http_code}" --connect-timeout 2 http://{} 2>/dev/null'.format(target_ip))
    return result.strip() == "200"


def launch_attack(attacker, victim_ip='10.0.0.2', packet_count=300):
    """Launch SYN flood attack from attacker host."""
    info('[*] Launching SYN flood attack\n')
    cmd = f'sudo python3 syn_flood.py -t {victim_ip} -p 80 -c {packet_count}'
    attacker.cmd(cmd)


def show_connections(victim, duration=3):
    """Monitor and display half-open connections on victim."""
    info('[*] Monitoring connections:\n')
    for i in range(duration):
        syn_recv = victim.cmd("netstat -an 2>/dev/null | grep SYN_RECV | wc -l").strip()
        established = victim.cmd("netstat -an 2>/dev/null | grep ESTABLISHED | wc -l").strip()
        info(f'    [{i+1}s] SYN_RECV={syn_recv}, ESTABLISHED={established}\n')
        time.sleep(1)


def run_full_demo(net):
    """Execute 4-phase demonstration."""
    attacker = net.get('attacker')
    victim = net.get('victim')
    client = net.get('client')
    
    victim_ip = '10.0.0.2'
    
    # ========== PHASE 1: SETUP ==========
    print("\n" + "="*70)
    print(" PHASE 1: SETUP")
    print("="*70)
    
    info('*** Testing connectivity\n')
    net.pingAll()
    
    start_web_server(victim)
    
    if check_server(client, victim_ip):
        info('*** Web server is responding\n')
    else:
        info('*** Warning: Server not responding\n')
    
    # ========== PHASE 2: ATTACK (UNDEFENDED) ==========
    print("\n" + "="*70)
    print(" PHASE 2: ATTACK WITHOUT DEFENSES")
    print("="*70)
    
    clear_defenses(victim)
    info('*** Server is vulnerable (no defenses active)\n')
    
    launch_attack(attacker, victim_ip, packet_count=300)
    
    info('\n*** Checking server status during attack:\n')
    show_connections(victim, duration=3)
    
    if check_server(client, victim_ip):
        info('*** Server still responding (degraded performance)\n')
    else:
        info('*** Server NOT responding - Attack successful!\n')
    
    # ========== PHASE 3: APPLY DEFENSES ==========
    print("\n" + "="*70)
    print(" PHASE 3: APPLYING DEFENSES")
    print("="*70)
    
    apply_defenses(victim)
    
    info('*** Waiting for connections to clear...\n')
    time.sleep(3)
    
    # ========== PHASE 4: ATTACK (DEFENDED) ==========
    print("\n" + "="*70)
    print(" PHASE 4: ATTACK WITH DEFENSES ENABLED")
    print("="*70)
    
    launch_attack(attacker, victim_ip, packet_count=300)
    
    info('\n*** Checking server status during attack:\n')
    show_connections(victim, duration=3)
    
    if check_server(client, victim_ip):
        info('*** Server IS responding - Defenses are effective!\n')
    else:
        info('*** Server not responding - Defenses may need tuning\n')
    
    # ========== SUMMARY ==========
    print("\n" + "="*70)
    print(" DEMONSTRATION COMPLETE")
    print("="*70)
    print("""
Key Observations:
  1. Without defenses: SYN flood overwhelms server, clients can't connect
  2. With defenses: Server handles attack and maintains connectivity
  
Defenses Deployed:
  • SYN Cookies: Avoid allocating resources for half-open connections
  • Rate Limiting: Drop SYN packets exceeding 25/second
  • Connection Limits: Max 20 connections per source IP

Real-World Context:
  • These are standard defenses used by ISPs and cloud providers
  • No single defense is perfect - layered approach provides resilience
  • SYN cookies enabled by default on modern Linux systems
""")


def main():
    parser = argparse.ArgumentParser(
        description="SYN Flood Attack & Defense Simulation with Mininet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Modes:
  full  - Run complete 4-phase demonstration (default)
  cli   - Start Mininet CLI for manual testing
  
Examples:
  sudo python run_simulation.py --mode full
  sudo python run_simulation.py --mode cli
        """
    )
    
    parser.add_argument(
        "--mode",
        choices=["full", "cli"],
        default="full",
        help="Execution mode (default: full)"
    )
    
    args = parser.parse_args()
    
    check_root()
    load_mininet()
    setLogLevel('info')
    
    net = create_network()
    
    try:
        info('*** Starting network\n')
        net.start()
        
        if args.mode == "full":
            run_full_demo(net)
        elif args.mode == "cli":
            info('*** Starting Mininet CLI\n')
            info('*** Available hosts: attacker, victim, client\n')
            info('*** Example commands:\n')
            info('***   victim python3 -m http.server 80 &\n')
            info('***   client curl http://10.0.0.2/\n')
            info('***   attacker sudo python3 syn_flood.py -t 10.0.0.2 -c 500\n\n')
            CLI(net)
    
    except KeyboardInterrupt:
        info('\n*** Interrupted by user\n')
    
    finally:
        info('*** Stopping network\n')
        net.stop()


if __name__ == '__main__':
    main()
