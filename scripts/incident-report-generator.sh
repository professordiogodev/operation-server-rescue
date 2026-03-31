#!/bin/bash
# Incident Report Generator v1.0
# BUG: This script has several errors. Fix them to generate the report.

REPORT_FILE="/tmp/incident-report-$(date +%Y%m%d).txt

echo "=== NOVATECH INCIDENT REPORT ===" > $REPORT_FILE
echo "Generated: $(date)" >> $REPORT_FILE
echo "Analyst: $(whoami)" >> $REPORT_FILE
echo "" >> $REPORT_FILE

echo "--- Suspicious Processes ---" >> $REPORT_FILE
grep -E "xmrig|reverse-shell|hidden-shell|crypto" /var/log/ps-snapshot.txt >> $REPORT_FILE
echo "" >> $REPORT_FIL

echo "--- Malicious Network Connections ---" >> $REPORT_FILE
grep -E "evil|4444|9090" /var/log/netstat-snapshot.txt >> $REPORT_FILE
echo "" >> $REPORT_FILE

echo "--- Brute Force Evidence ---" >> $REPORT_FILE
grep "Failed password" /var/log/auth.log | wc -l >> $REPORT_FILE
echo "failed login attempts detected" >> $REPORT_FILE
echo "" >> $REPORT_FILE

echo "--- Malicious Cron Jobs ---" >> $REPORT_FILE
cat /etc/cron.d/system-update >> $REPORT_FILE
echo "" >> $REPORT_FILE

echo "Report saved to: $REPORT_FILE"
echo "Done!"
