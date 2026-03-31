#!/usr/bin/env python3
"""
NovaTech Incident Report Generator
Students will extend this script to automate report creation.
"""

import os
from datetime import datetime

BASE_DIR = os.path.expanduser("~/novatech-server")

def read_file(relative_path):
    """Read a file from the server directory."""
    full_path = os.path.join(BASE_DIR, relative_path)
    with open(full_path, "r") as f:
        return f.read()

def count_pattern(filepath, pattern):
    """Count how many lines in a file contain the pattern."""
    content = read_file(filepath)
    count = 0
    for line in content.strip().split("\n"):
        if pattern in line:
            count = count + 1
    return count

def extract_matching_lines(filepath, pattern):
    """Return all lines from a file that contain the pattern."""
    content = read_file(filepath)
    matches = []
    for line in content.strip().split("\n"):
        if pattern in line:
            matches.append(line.strip())
    return matches

def generate_report():
    """Generate the incident report."""
    report_lines = []

    report_lines.append("=" * 60)
    report_lines.append("  NOVATECH INCIDENT REPORT — AUTOMATED")
    report_lines.append("=" * 60)
    report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append(f"Analyst: {os.environ.get('USER', 'unknown')}")
    report_lines.append("")

    # ── Section 1: Brute Force Analysis ──
    report_lines.append("--- 1. BRUTE FORCE ANALYSIS ---")
    failed_logins = count_pattern("var/log/auth.log", "Failed password")
    report_lines.append(f"Failed SSH login attempts: {failed_logins}")

    brute_force_lines = extract_matching_lines("var/log/auth.log", "Failed password")
    attacker_ips = {}
    for line in brute_force_lines:
        # Extract IP: "Failed password for root from 203.0.113.44 port ..."
        parts = line.split("from ")
        if len(parts) > 1:
            ip = parts[1].split(" ")[0]
            if ip in attacker_ips:
                attacker_ips[ip] = attacker_ips[ip] + 1
            else:
                attacker_ips[ip] = 1

    for ip, count in attacker_ips.items():
        report_lines.append(f"  Attacker IP: {ip} ({count} attempts)")
    report_lines.append("")

    # ── Section 2: TODO — students fill this in ──
    report_lines.append("--- 2. SUSPICIOUS PROCESSES ---")
    report_lines.append("TODO: Read var/log/ps-snapshot.txt")
    report_lines.append("TODO: Find lines containing 'xmrig', 'reverse', 'hidden', 'crypto', or 'evil'")
    report_lines.append("TODO: Print each suspicious process line")
    report_lines.append("")

    # ── Section 3: TODO — students fill this in ──
    report_lines.append("--- 3. MALICIOUS NETWORK CONNECTIONS ---")
    report_lines.append("TODO: Read var/log/netstat-snapshot.txt")
    report_lines.append("TODO: Find ESTABLISHED connections to suspicious destinations")
    report_lines.append("TODO: Print each malicious connection")
    report_lines.append("")

    # ── Section 4: TODO — students fill this in ──
    report_lines.append("--- 4. WEB ATTACK SUMMARY ---")
    report_lines.append("TODO: Read var/log/access.log")
    report_lines.append("TODO: Count total requests, total 403s, and total 404s")
    report_lines.append("TODO: Print the counts")
    report_lines.append("")

    # ── Section 5: Malicious Cron (provided) ──
    report_lines.append("--- 5. MALICIOUS CRON JOBS ---")
    cron_path = os.path.join(BASE_DIR, "etc/cron.d/system-update")
    if os.path.exists(cron_path):
        report_lines.append("⚠️  Malicious cron file STILL EXISTS:")
        cron_content = read_file("etc/cron.d/system-update")
        for line in cron_content.strip().split("\n"):
            report_lines.append(f"  {line}")
    else:
        report_lines.append("✅ Malicious cron file has been removed.")
    report_lines.append("")

    # ── Write the report ──
    report_lines.append("=" * 60)
    report_lines.append("  END OF REPORT")
    report_lines.append("=" * 60)

    report_text = "\n".join(report_lines)
    print(report_text)

    # Save to file
    output_path = os.path.join(BASE_DIR, "AUTOMATED-REPORT.txt")
    with open(output_path, "w") as f:
        f.write(report_text)
    print(f"\nReport saved to: {output_path}")

if __name__ == "__main__":
    generate_report()
