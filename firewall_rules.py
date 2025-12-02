#!/usr/bin/env python3
"""
Firewall Rules for SYN Flood Defense

Applies three essential defense mechanisms:
1. SYN Cookies - Encodes state in sequence number, no resource allocation
2. Rate Limiting - iptables rules to cap SYN packet rate
3. Connection Limiting - Max connections per source IP

Educational purposes only.
"""

import subprocess
import sys


def run_cmd(cmd):
    """Execute shell command safely."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"[!] Command failed: {cmd}")
        print(f"[!] Error: {e.stderr}")
        return None


def apply_defenses(victim, interface="eth0"):
    """
    Apply essential SYN flood defense mechanisms.
    
    Args:
        victim: Mininet host object to apply defenses on
        interface: Network interface (default: eth0)
    """
    print("\n[*] Applying SYN flood defenses...\n")
    
    # Defense 1: SYN Cookies
    # Encodes connection state in TCP sequence number, avoids resource allocation
    # until full handshake completes
    victim.cmd('sysctl -w net.ipv4.tcp_syncookies=1 > /dev/null 2>&1')
    victim.cmd('sysctl -w net.ipv4.tcp_max_syn_backlog=4096 > /dev/null 2>&1')
    print("[✓] Defense 1: SYN Cookies enabled")
    print("    → Encodes connection state in TCP sequence number")
    print("    → No resource allocation for half-open connections\n")
    
    # Defense 2: Rate Limiting
    # iptables rules to limit incoming SYN packet rate
    victim.cmd('iptables -N SYN_FLOOD 2>/dev/null || true')
    victim.cmd('iptables -F SYN_FLOOD 2>/dev/null || true')
    victim.cmd('iptables -A SYN_FLOOD -m limit --limit 25/second --limit-burst 50 -j RETURN')
    victim.cmd('iptables -A SYN_FLOOD -j DROP')
    victim.cmd('iptables -I INPUT -p tcp --syn -j SYN_FLOOD')
    print("[✓] Defense 2: Rate Limiting enabled")
    print("    → Limits SYN packets to 25/second with 50-packet burst")
    print("    → Excess packets are dropped\n")
    
    # Defense 3: Connection Limiting
    # Prevent single IP from monopolizing connection slots
    victim.cmd(f'iptables -A INPUT -p tcp --syn -m connlimit --connlimit-above 20 -j DROP')
    print("[✓] Defense 3: Connection Limiting enabled")
    print("    → Maximum 20 concurrent connections per source IP")
    print("    → Prevents single attacker from taking all slots\n")
    
    print("[+] All defenses active\n")


def clear_defenses(victim):
    """
    Remove all defense mechanisms.
    
    Args:
        victim: Mininet host object
    """
    print("\n[*] Clearing defenses...\n")
    
    victim.cmd('sysctl -w net.ipv4.tcp_syncookies=0 > /dev/null 2>&1')
    victim.cmd('iptables -F 2>/dev/null || true')
    victim.cmd('iptables -X SYN_FLOOD 2>/dev/null || true')
    
    print("[✓] Defenses removed\n")


def show_iptables():
    """Display current iptables rules."""
    print("\n[*] Current iptables rules:\n")
    print("-" * 60)
    result = run_cmd("iptables -L -n -v 2>/dev/null || echo 'iptables command failed'")
    if result:
        print(result)
    print("-" * 60 + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--show":
        show_iptables()
    else:
        print("Usage: python firewall_rules.py [--show]")
        print("This module is imported by run_simulation.py")
