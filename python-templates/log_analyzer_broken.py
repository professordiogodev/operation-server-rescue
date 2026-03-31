#!/usr/bin/env python3
"""
NovaTech Access Log Analyzer v0.1
STATUS: BROKEN — the previous engineer left this half-finished.
Fix ALL the bugs to get it working!
There are 5 bugs total. Good luck.
"""

import os

LOG_FILE = "var/log/access.log"

def read_log(filepath)
    """Read the log file and return a list of lines."""
    with open(filepath, "r") as f:
        lines = f.readlines()
    return lines

def count_requests_by_ip(lines):
    """Count how many requests each IP made."""
    ip_counts = {}
    for line in lines:
        ip = line.split()[0]
        if ip in ip_counts:
            ip_counts[ip] = ip_counts[ip] + 1
        else:
            ip_counts[ip] = 1
    return ip_counts

def count_status_codes(lines):
    """Count occurrences of each HTTP status code."""
    status_counts = {}
    for line in lines:
        parts = line.split()
        status = parts[7]
        if status in status_counts:
            status_counts[status] = status_counts[status] + 1
        else:
            status_counts[status] == 1
    return status_counts

def find_suspicious_ips(ip_counts, threshold):
    """Find IPs with more requests than the threshold."""
    suspicious = []
    for ip, count in ip_counts.items():
        if count > threshold:
            suspicious.append(ip, count)
    return suspicious

def get_top_pages(lines, top_n=10):
    """Find the most requested pages."""
    page_counts = {}
    for line in lines:
        parts = line.split()
        page = parts[6]
        if page in page_counts:
            page_counts[page] = page_counts[page] + 1
        else:
            page_counts[page] = 1

    sorted_pages = sorted(page_counts.items(), key=lambda x: x[1], reverse=True)
    return sorted_pages[:top_n]

def main():
    print("=" * 50)
    print("  NovaTech Access Log Analyzer")
    print("=" * 50)
    print()

    # Read the log
    lines = read_log(LOG_FILE)
    print(f"Total requests: {len(lines)}")
    print()

    # Count by IP
    ip_counts = count_requests_by_ip(lines)
    print(f"Unique IPs: {len(ip_counts)}")
    print()

    # Find suspicious IPs (more than 20 requests)
    suspicious = find_suspicious_ips(ip_counts, 20)
    print("Suspicious IPs (>20 requests):")
    for ip, count in suspicious:
        print(f"  {ip}: {count} requests")
    print()

    # Status code breakdown
    status_counts = count_status_codes(lines)
    print("Status Code Breakdown:")
    for code, count in sorted(status_counts.items()):
        print(f"  HTTP {code}: {count}")
    print()

    # Top pages
    top_pages = get_top_pages(lines)
    print(f"Top {len(top_pages)} Requested Pages:")
    for page, count in top_pages:
        print(f"  {count:>5}x  {page}")
    print()

    # Summary
    total_errors = 0
    for code, count in status_counts.items():
        if code.startswith("4") or code.startswith("5"):
            total_errors = total_errors + count
    error_rate = (total_errors / len(lines)) * 100
    print(f"Error rate: {error_rate:.1f}%")
    print()
    print("Analysis complete!")

if __name__ == "__main__":
    main()
