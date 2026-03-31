# 🚨 Lab: Operation Server Rescue

## Overview

**Duration:** 2 hours  
**Difficulty:** Intermediate  
**Prerequisites:** Basic Linux commands (ls, cd, cat, grep, find, chmod, echo, mkdir, touch, mv, cp, rm, nano), basic Python

You've just been hired as the new junior DevOps engineer at **NovaTech Solutions**. It's your first day. At 9:01 AM, the senior engineer sends a single Slack message:

> *"Everything is on fire. The staging server is compromised. Production is next. Fix it. I'm on a plane. Good luck."*

You have access to the server. Seven chapters. One server. No senior engineer. Let's go.

---

## Setup

**1. Clone this repo:**

```bash
git clone https://github.com/professordiogodev/operation-server-rescue
cd operation-server-rescue
```

**2. Run the setup script:**

```bash
chmod +x setup.sh
./setup.sh
```

This builds the full simulated server at `~/novatech-server`.

**3. Enter the server:**

```bash
cd ~/novatech-server
```

---

## Chapter 1 — Log Analysis & Pipe Mastery (25 min)

> *Your first instinct: check the logs. But these logs are massive. You'll need to filter, sort, count, and chain commands to make sense of them.*

### 1.1 — Get Oriented

Explore the full directory structure:

```bash
find . -type f | head -30
```

How many files exist on this server?

```bash
find . -type f | wc -l
```

### 1.2 — Access Log Analysis

The web access log has hundreds of entries. You need to answer questions using **pipes** (`|`).

**How many total requests were logged?**

```bash
wc -l var/log/access.log
```

**What are the top 10 most requested pages?**

Use `awk` to extract the URL field (field 7), then sort and count:

```bash
awk '{print $7}' var/log/access.log | sort | uniq -c | sort -rn | head -10
```

> 💡 **Pipe breakdown:**
> - `awk '{print $7}'` → extracts the 7th column (the URL path)
> - `sort` → alphabetically groups identical lines together
> - `uniq -c` → counts consecutive duplicates
> - `sort -rn` → sorts numerically in reverse (highest first)
> - `head -10` → shows only the top 10

**Which IP addresses made the most requests?**

```bash
awk '{print $1}' var/log/access.log | sort | uniq -c | sort -rn | head -10
```

**❓ Question:** Which IP stands out as suspicious? How many requests did it make?

### 1.3 — Spot the Brute Force

**Find all 403 (Forbidden) responses:**

```bash
grep " 403 " var/log/access.log | awk '{print $1}' | sort | uniq -c | sort -rn
```

**What pages was the attacker targeting?**

```bash
grep "45.33.32.99" var/log/access.log | awk '{print $7}' | sort | uniq -c | sort -rn
```

### 1.4 — Spot the Scanner Bot

**Find all 404 (Not Found) responses and identify the scanner:**

```bash
grep " 404 " var/log/access.log | awk '{print $1}' | sort | uniq -c | sort -rn
```

**What was the scanner looking for?**

```bash
grep "198.51.100.77" var/log/access.log | awk '{print $7}' | sort | uniq -c | sort -rn
```

**❓ Question:** Why would an attacker look for paths like `/.env`, `/.git/config`, or `/phpmyadmin`?

### 1.5 — Auth Log Deep Dive

**How many failed SSH login attempts were there?**

```bash
grep "Failed password" var/log/auth.log | wc -l
```

**What happened right after the brute force?**

```bash
cat var/log/auth.log
```

Read it line by line. Reconstruct the timeline:

**❓ Questions:**
1. Which IP was doing the brute force?
2. Which user account did they eventually get into?
3. What commands did the attacker run with `sudo`?

### 1.6 — Application Log Triage

**Extract only errors and fatals, with a count:**

```bash
grep -cE "ERROR|FATAL" var/log/app.log
```

**Find the fatal event:**

```bash
grep "FATAL" var/log/app.log
```

**Show the 3 lines before the fatal error for context (using `-B`):**

```bash
grep -B3 "FATAL" var/log/app.log
```

**❓ Question:** What caused the application to shut down?

### 1.7 — Python Log Analysis (Bash vs Python)

The `awk | sort | uniq -c` pipeline is great for quick analysis. But what if you need to group by hour, calculate percentages, or build a summary? That's where Python shines.

**Create a Python script to analyze requests by hour:**

```bash
nano opt/python/hourly_analysis.py
```

Type this script:

```python
#!/usr/bin/env python3
"""Analyze access.log requests grouped by hour."""

log_path = "var/log/access.log"

# Read all lines
with open(log_path, "r") as f:
    lines = f.readlines()

# Count requests per hour
hourly_counts = {}
for line in lines:
    # The timestamp looks like: [30/Mar/2025:14:23:01 +0000]
    # We want the hour part — split by ":" and grab the first piece after the date
    timestamp = line.split("[")[1]   # everything after "["
    hour = timestamp.split(":")[1]   # the hour is the 2nd piece (index 1)

    if hour in hourly_counts:
        hourly_counts[hour] = hourly_counts[hour] + 1
    else:
        hourly_counts[hour] = 1

# Sort by hour and display
print("Hour  | Requests | Bar")
print("------+----------+--------------------")
for hour in sorted(hourly_counts.keys()):
    count = hourly_counts[hour]
    bar = "#" * (count // 2)   # simple visual bar
    print(f"  {hour}  |   {count:>4}   | {bar}")

print(f"\nTotal: {len(lines)} requests")
```

**Run it:**

```bash
python3 opt/python/hourly_analysis.py
```

> 💡 **Why Python here?** The bash pipeline `awk | sort | uniq -c` gives you a flat count. Python lets you format the output, add a visual bar chart, and easily extend the logic (e.g., calculate percentages, filter by status code, etc.). In DevOps, you'll write quick Python scripts like this to generate reports from log data.

**❓ Question:** Which hour had the most traffic? Does that correlate with what you found in the auth.log?

---

## Chapter 2 — Users, Permissions & Forensics (20 min)

> *The logs told you WHAT happened. Now find out WHO did it and what they left behind.*

### 2.1 — Audit the Users

Examine the user accounts on the system:

```bash
cat etc/passwd
```

**Extract only usernames and their shells:**

```bash
awk -F: '{print $1, $7}' etc/passwd
```

> 💡 `-F:` tells awk to use `:` as the delimiter instead of spaces.

**Which users can actually log in?** (shell is `/bin/bash`)

```bash
grep "/bin/bash" etc/passwd | awk -F: '{print $1}'
```

**❓ Question:** Which user looks like it shouldn't be here?

### 2.2 — Who Has Sudo?

```bash
grep "sudo" etc/group
```

**❓ Question:** Should `jdoe` have sudo access given what you found in the auth log?

### 2.3 — Investigate Home Directories

**Compare the permissions:**

```bash
ls -la home/
```

**❓ Question:** What's wrong with `rogue`'s home directory permissions? (Hint: compare to `admin`)

**Dig into jdoe's history:**

```bash
cat home/jdoe/.bash_history
```

**Check for exposed secrets:**

```bash
cat home/jdoe/.env
```

**❓ Question:** What two critical mistakes are visible in jdoe's home directory?

### 2.4 — The Rogue User

```bash
ls -la home/rogue/
cat home/rogue/keylogger.sh
cat home/rogue/exfil-list.txt
```

**❓ Question:** What was the attacker planning to exfiltrate?

### 2.5 — Find the SUID Trap

SUID (Set User ID) files run with the **owner's permissions** — if owned by root, anyone who runs them gets root access. This is a classic persistence technique.

**Find files with the SUID bit set:**

```bash
find . -perm -4000 2>/dev/null
```

> 💡 `-perm -4000` matches files where the SUID bit (4000) is set. `2>/dev/null` hides errors.

**Examine the suspicious file:**

```bash
ls -la tmp/.hidden-shell
cat tmp/.hidden-shell
```

**❓ Question:** Why is a SUID shell in `/tmp` dangerous?

### 2.6 — Check for Symlink Tricks

```bash
ls -la tmp/definitely-not-passwd
```

**❓ Question:** What does this symlink point to? Why would an attacker create this?

---

## Chapter 3 — Process & Resource Analysis (15 min)

> *Time to see what's actually running on this machine.*

### 3.1 — Analyze the Process Snapshot

```bash
cat var/log/ps-snapshot.txt
```

That's a lot of processes. Let's filter.

**Find the highest CPU consumers:**

```bash
sort -k3 -rn var/log/ps-snapshot.txt | head -5
```

> 💡 `-k3` sorts by the 3rd column (%CPU), `-rn` = reverse numeric.

**Find the highest memory consumers:**

```bash
sort -k4 -rn var/log/ps-snapshot.txt | head -5
```

### 3.2 — Identify Malicious Processes

**Search for anything suspicious:**

```bash
grep -E "xmrig|hidden|evil|crypto|reverse" var/log/ps-snapshot.txt
```

**❓ Questions:**
1. What is `xmrig`? (If you don't know, think about what a "mining pool" does.)
2. What is the `reverse-shell.sh` process doing?
3. How much CPU is the crypto miner using?
4. Which user is running each malicious process?

### 3.3 — Disk Space Analysis

```bash
cat var/log/disk-usage.txt
```

**❓ Question:** The root filesystem is at 93%. Why is this critical for a server?

### 3.4 — Build a Kill List

Create a file listing the PIDs you would kill:

```bash
grep -E "xmrig|hidden|evil|crypto|reverse" var/log/ps-snapshot.txt | awk '{print $2}' > tmp/kill-list.txt
cat tmp/kill-list.txt
```

In a real scenario, you'd run:

```bash
# DON'T run this — it's just for understanding
# while read pid; do kill -9 "$pid"; done < tmp/kill-list.txt
```

---

## Chapter 4 — Networking & Firewall (15 min)

> *The attacker is communicating with external servers. Find and document the connections.*

### 4.1 — Analyze Network Connections

```bash
cat var/log/netstat-snapshot.txt
```

**Find all ESTABLISHED (active) connections:**

```bash
grep "ESTABLISHED" var/log/netstat-snapshot.txt
```

**Find connections to suspicious destinations:**

```bash
grep -E "evil|45.33.32" var/log/netstat-snapshot.txt
```

**❓ Questions:**
1. Which ports have connections to the attacker's IP?
2. What is port 4444 typically used for in hacking?
3. What data is being exfiltrated over port 443?

### 4.2 — Audit the Firewall

```bash
cat etc/nginx/firewall-rules.txt
```

**Find rules that shouldn't exist:**

```bash
grep -E "unknown|\?\?\?|DANGER" etc/nginx/firewall-rules.txt
```

**❓ Questions:**
1. Which firewall rules were added by the attacker?
2. Why is exposing Redis (port 6379) without auth dangerous?
3. Why should port 3000 (the app) not be public?
4. What change should be made to the SSH rule?

### 4.3 — Write Firewall Fix Commands

Create a script with the firewall fixes:

```bash
cat > tmp/firewall-fix.sh << 'EOF'
#!/bin/bash
# Emergency Firewall Fixes

# Block attacker's reverse shell port
echo "iptables -D INPUT -p tcp --dport 4444 -j ACCEPT"
echo "iptables -A INPUT -p tcp --dport 4444 -j DROP"

# Block crypto miner port
echo "iptables -D INPUT -p tcp --dport 9090 -j ACCEPT"
echo "iptables -A INPUT -p tcp --dport 9090 -j DROP"

# Restrict Redis to localhost only
echo "iptables -D INPUT -p tcp --dport 6379 -j ACCEPT"
echo "iptables -A INPUT -p tcp -s 127.0.0.1 --dport 6379 -j ACCEPT"

# Restrict app port to internal network
echo "iptables -D INPUT -p tcp --dport 3000 -j ACCEPT"
echo "iptables -A INPUT -p tcp -s 192.168.0.0/16 --dport 3000 -j ACCEPT"

# Restrict SSH to office IP
echo "iptables -D INPUT -p tcp --dport 22 -j ACCEPT"
echo "iptables -A INPUT -p tcp -s 192.168.1.0/24 --dport 22 -j ACCEPT"

echo "Firewall rules updated!"
EOF
chmod +x tmp/firewall-fix.sh
cat tmp/firewall-fix.sh
```

---

## Chapter 5 — Cron, Scripts & Persistence (20 min)

> *Attackers don't just break in — they make sure they can come back. Find and neutralize their persistence mechanisms.*

### 5.1 — Audit Cron Jobs

**Look at all cron files:**

```bash
ls -la etc/cron.d/
```

**Read the suspicious one:**

```bash
cat etc/cron.d/system-update
```

**Read the legitimate one for comparison:**

```bash
cat etc/cron.d/novatech-jobs
```

**❓ Questions:**
1. How often does the reverse shell reconnect?
2. How often is data being exfiltrated?
3. What does `cleanup-logs.sh` do, and why is it clever from the attacker's perspective?

### 5.2 — Analyze Every Script

List all scripts:

```bash
ls -la opt/scripts/
```

Read each one and classify it as **legitimate** or **malicious**:

```bash
for script in opt/scripts/*.sh; do
    echo "========================================="
    echo "FILE: $script"
    echo "PERMISSIONS: $(ls -la "$script" | awk '{print $1}')"
    echo "========================================="
    cat "$script"
    echo ""
done
```

> 💡 This is a `for` loop in bash! It iterates over every `.sh` file and prints its details.

Fill in this classification:

| Script | Purpose | Verdict |
|--------|---------|---------|
| `backup-db.sh` | ? | Legit / Malicious |
| `healthcheck.sh` | ? | Legit / Malicious |
| `deploy.sh` | ? | Legit / Malicious |
| `reverse-shell.sh` | ? | Legit / Malicious |
| `exfil-data.sh` | ? | Legit / Malicious |
| `cleanup-logs.sh` | ? | Legit / Malicious |

### 5.3 — Neutralize the Threats

**Remove the malicious cron file:**

```bash
rm etc/cron.d/system-update
```

**Verify it's gone:**

```bash
ls etc/cron.d/
```

**Disable malicious scripts (remove execute permissions):**

```bash
chmod 000 opt/scripts/reverse-shell.sh
chmod 000 opt/scripts/exfil-data.sh
chmod 000 opt/scripts/cleanup-logs.sh
```

**Remove the SUID shell:**

```bash
rm tmp/.hidden-shell
```

**Remove the rogue user's tools:**

```bash
rm -rf home/rogue/*
```

### 5.4 — Read Admin's Email

The monitoring system was sending alerts. Did anyone notice?

```bash
cat var/mail/admin
```

**❓ Question:** The alerts arrived at 03:20, 03:25, and 04:00. What does this tell you about the incident response?

---

## Chapter 6 — The Final Boss (15 min)

> *There's a hidden directory on the server. Find it, decode the messages, fix a broken script, and capture the flag.*

### 6.1 — Find the Secret Tunnel

**Search for hidden directories at the root of the server:**

```bash
find ~/novatech-server -maxdepth 1 -type d -name ".*"
```

```bash
ls -la ~/novatech-server/.secret-tunnel/
```

### 6.2 — Decode the Base64 Message

```bash
cat .secret-tunnel/encoded-message.b64
```

That's Base64-encoded text. Decode it:

```bash
base64 -d .secret-tunnel/encoded-message.b64
```

> 💡 `base64 -d` decodes Base64 text back to readable content.

### 6.3 — Crack the ASCII Cipher

```bash
cat .secret-tunnel/cipher.txt
```

The numbers are ASCII codes. Decode them with `awk` and `printf`:

```bash
echo "72 101 108 108 111 87 111 114 108 100" | tr ' ' '\n' | while read code; do printf "\\$(printf '%03o' "$code")"; done; echo
```

> 💡 **How this works:**
> - `tr ' ' '\n'` → puts each number on its own line
> - `while read code` → reads each number
> - `printf '%03o'` → converts decimal to octal
> - `printf "\\..."` → prints the ASCII character for that octal value

That bash one-liner is... not pretty. Try it in Python instead — much more readable:

```bash
python3 -c "
codes = [72, 101, 108, 108, 111, 87, 111, 114, 108, 100]
result = ''
for code in codes:
    result = result + chr(code)
print(result)
"
```

> 💡 `chr()` converts an integer to its ASCII character. This is a great example of when Python is cleaner than bash.

### 6.4 — Assemble the Flag

Find the flag pieces scattered on the server:

```bash
find ~/novatech-server -name "flag-piece-*" -type f
```

Read them in order:

```bash
cat tmp/flag-piece-1.txt
cat tmp/puzzle/flag-piece-2.txt
cat tmp/puzzle/flag-piece-3.txt
```

Or do it in one command:

```bash
find ~/novatech-server -name "flag-piece-*" | sort | xargs cat
```

### 6.5 — Fix the Broken Script

The incident report generator has bugs. Open it:

```bash
cat opt/scripts/incident-report-generator.sh
```

**Find and fix the errors.** There are **3 bugs**:

> **Hints:**
> 1. Look at line 5 — something is missing at the end of the string.
> 2. Look for a typo in a variable name.
> 3. Check if the script can actually be executed (permissions).

Fix the script with `nano`:

```bash
nano opt/scripts/incident-report-generator.sh
```

After fixing, make it executable and run it:

```bash
chmod u+rx opt/scripts/incident-report-generator.sh
./opt/scripts/incident-report-generator.sh
```

> ⚠️ The script references absolute paths from the simulated server, so it will show grep errors. That's fine — the goal is fixing the syntax bugs.

---

## Chapter 7 — Python Scripting for Incident Response (20 min)

> *Bash is perfect for quick one-liners. But when you need to parse, transform, and generate structured output, Python is your best friend. Every DevOps engineer needs both.*

### 7.1 — Fix the Broken Log Analyzer

The previous engineer left a half-finished Python log analyzer. It has **5 bugs**.

**Read the broken script first:**

```bash
cat opt/python/log_analyzer_broken.py
```

Take your time. Read every function. The bugs range from obvious syntax errors to subtle logic mistakes.

**Copy it to a working file and start fixing:**

```bash
cp opt/python/log_analyzer_broken.py opt/python/log_analyzer.py
nano opt/python/log_analyzer.py
```

> **Hints (try without these first!):**
>
> 1. A function definition is missing something at the end of the line.
> 2. One assignment operator is wrong — it should store a value, not compare.
> 3. `append()` is called with the wrong number of arguments somewhere. How do you pass two values as a single item?
> 4. `import os` at the top is never used — remove it. It won't crash, but it's sloppy. (This is a freebie.)
> 5. In `count_status_codes`, what index is the HTTP status code really at? Write out a sample log line, split it by spaces, and count the fields starting from 0.

**Test it after each fix:**

```bash
python3 opt/python/log_analyzer.py
```

Keep fixing until it runs cleanly and shows a full analysis.

**❓ Question:** Once the script works, what does it tell you about the error rate on this server?

### 7.2 — Extend the Automated Report Generator

There's a partially-complete report generator at `opt/python/report_generator.py`. Section 1 (Brute Force Analysis) is done. Sections 2–4 are marked with `TODO`.

**Read the existing script:**

```bash
cat opt/python/report_generator.py
```

**Run it to see the current output:**

```bash
python3 opt/python/report_generator.py
```

You should see Section 1 filled in and Sections 2–4 showing TODO placeholders.

**Your mission: replace the TODOs with working code.**

```bash
nano opt/python/report_generator.py
```

Here's what each section needs:

**Section 2 — Suspicious Processes:**

Replace the TODO block with code that reads the process snapshot and finds malicious processes. Use the helper functions already defined in the script:

```python
    # ── Section 2: Suspicious Processes ──
    report_lines.append("--- 2. SUSPICIOUS PROCESSES ---")
    suspicious_keywords = ["xmrig", "reverse", "hidden", "crypto", "evil"]
    ps_content = read_file("var/log/ps-snapshot.txt")
    found_any = False
    for line in ps_content.strip().split("\n"):
        for keyword in suspicious_keywords:
            if keyword in line.lower():
                report_lines.append(f"  ⚠️  {line.strip()}")
                found_any = True
                break
    if not found_any:
        report_lines.append("  ✅ No suspicious processes found.")
    report_lines.append("")
```

**Section 3 — Malicious Network Connections:**

```python
    # ── Section 3: Malicious Network Connections ──
    report_lines.append("--- 3. MALICIOUS NETWORK CONNECTIONS ---")
    evil_patterns = ["evil", "4444", "9090", "45.33.32"]
    net_content = read_file("var/log/netstat-snapshot.txt")
    for line in net_content.strip().split("\n"):
        for pattern in evil_patterns:
            if pattern in line:
                report_lines.append(f"  ⚠️  {line.strip()}")
                break
    report_lines.append("")
```

**Section 4 — Web Attack Summary (try this one yourself!):**

This one is your challenge. You need to:

1. Read `var/log/access.log`
2. Loop through every line
3. Count total lines, lines containing `" 403 "`, and lines containing `" 404 "`
4. Append the counts to `report_lines`

> 💡 Remember: when searching for status codes in log lines, include the spaces around the code (e.g., `" 403 "`) to avoid matching numbers inside IPs or byte counts.

**Test your completed script:**

```bash
python3 opt/python/report_generator.py
```

**Check the saved report:**

```bash
cat ~/novatech-server/AUTOMATED-REPORT.txt
```

**❓ Questions:**
1. Why is it better to automate incident reports rather than writing them by hand?
2. The helper function `extract_matching_lines()` exists but Sections 2 and 3 didn't use it. Can you refactor Section 3 to use it instead of repeating the pattern-matching loop?

---

## 🏆 Final Deliverable — Incident Report

Create a comprehensive incident report using everything you've learned. Use `nano` to write it:

```bash
nano ~/novatech-server/INCIDENT-REPORT.txt
```

Your report should contain:

1. **Timeline** — When did the attack start? What happened in what order?
2. **Attack Vector** — How did the attacker get in?
3. **Attacker Actions** — What did they install/create/modify?
4. **Indicators of Compromise (IoCs)** — Suspicious IPs, files, ports, users
5. **Remediation Actions** — What you did to fix it
6. **Recommendations** — How to prevent this in the future

---

## 🧠 Command Reference — New Concepts

| Command / Concept | What It Does |
|---|---|
| `command1 \| command2` | **Pipe** — sends output of command1 as input to command2 |
| `awk '{print $N}'` | Extracts the Nth column from text |
| `awk -F: '{print $1}'` | Uses `:` as the column delimiter |
| `sort` | Sorts lines alphabetically |
| `sort -rn` | Sorts numerically, highest first |
| `sort -k3 -rn` | Sorts by the 3rd column, numerically reversed |
| `uniq -c` | Counts consecutive duplicate lines |
| `wc -l` | Counts the number of lines |
| `head -N` | Shows the first N lines |
| `grep -E "a\|b"` | Extended grep — matches pattern a OR b |
| `grep -B3` | Shows 3 lines Before each match |
| `grep -c` | Counts matches instead of printing them |
| `grep -v` | Inverts match — shows lines that do NOT match |
| `grep -r` | Searches recursively through directories |
| `find . -perm -4000` | Finds files with the SUID bit set |
| `find . -name "*.sh"` | Finds files by name pattern |
| `find . -maxdepth 1` | Searches only the current level |
| `base64 -d` | Decodes Base64-encoded text |
| `xargs` | Passes output of one command as arguments to another |
| `> file` | Redirects output — creates/overwrites file |
| `>> file` | Redirects output — appends to file |
| `2>/dev/null` | Discards error messages |
| `for x in ...; do ...; done` | Bash for loop |
| `chmod 000` | Removes all permissions from a file |
| `chmod 4755` | Sets SUID + rwxr-xr-x (dangerous on scripts) |
| `ln -sf` | Creates a symbolic link |
| `python3 script.py` | Run a Python script from the terminal |
| `python3 -c "code"` | Run inline Python from the terminal |
| `chr(n)` | Python: converts an integer to its ASCII character |
| `open() / readlines()` | Python: read a file into a list of lines |
| `str.split()` | Python: split a string into parts |
| `dict[key]` | Python: dictionary for counting/grouping |
| `sorted(dict.items(), key=...)` | Python: sort a dictionary by value |
| `f"text {var}"` | Python: f-string for formatted output |

---

## Scoring (Optional)

| Task | Points |
|---|---|
| Identified the brute force IP and request count | 10 |
| Found the scanner bot and explained its targets | 10 |
| Reconstructed the auth.log attack timeline | 15 |
| Python: hourly analysis script works and identifies attack hour | 10 |
| Identified all 3 malicious processes | 10 |
| Found the SUID shell and explained the risk | 10 |
| Correctly classified all 6 scripts | 10 |
| Identified all dangerous firewall rules | 10 |
| Removed malicious cron, scripts, SUID shell | 10 |
| Decoded the Base64 message | 5 |
| Cracked the ASCII cipher (bash or Python) | 5 |
| Assembled the flag | 5 |
| Fixed all 3 bugs in the bash report generator | 10 |
| Python: fixed all 5 bugs in log_analyzer_broken.py | 15 |
| Python: completed Sections 2–4 of the report generator | 15 |
| Wrote a complete incident report | 15 |
| **TOTAL** | **165** |

| Score | Rank |
|---|---|
| 145–165 | 🏆 Senior Incident Responder |
| 120–144 | 🔥 Security Engineer |
| 90–119 | 💻 Junior DevOps |
| 60–89 | 📖 Keep Studying |
| < 60 | 🔄 Re-do the Lab |

**Congratulations, engineer. The server is saved.** 🎉
