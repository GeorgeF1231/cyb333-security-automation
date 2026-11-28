# Log Monitoring and Alerting System

A Python script that reads a Linux authentication log, looks for repeated failed SSH logins from one IP address, and writes an alert report.

## Status

In progress for CYB 333 Security Automation. Current version reads the log file and handles a missing file, a permission error, and an empty file.

## Files

- `log_monitor.py`: the script
- `sample_auth.log`: a sample log with made-up entries and reserved example IP addresses

## How to run

Run `log_monitor.py` with Python 3. The script looks for `sample_auth.log` in the same folder.

## Planned features

- Count failed logins per IP address and track the usernames targeted
- Alert when an IP address reaches a threshold set by the user
- Save a report to a text file
- Skip lines that do not match the expected format