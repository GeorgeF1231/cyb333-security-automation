# Log Monitor

A Python script that reads an SSH authentication log, counts failed logins for each IP address, and raises an alert when an IP reaches a threshold set by the user. The results are saved to a report file. This project was built for CYB 333 (Security Automation).

## Objectives

- Read a static log file safely, with error handling.
- Find failed SSH login attempts and pull out the time, username, and IP address.
- Count failed logins for each IP address.
- Alert on IP addresses that reach a user-set threshold.
- Save a report that can be reviewed later.

## Features

- Reads the log file from the same folder as the script, so it runs from any location.
- Handles a missing file, a file with no read permission, and an empty file with a clear message.
- Ignores lines that are not failed logins, including blank lines, accepted logins, CRON entries, and incomplete lines.
- Shows the failure count, the usernames tried, and the first and last time seen for each IP.
- Asks for an alert threshold. Pressing Enter uses the default of 5. Invalid input (text or a number below 1) gets an error message and a new prompt.
- Saves the full report to `alert_report.txt`.

## Requirements

- Python 3 (tested with Python 3.12)
- No extra packages. The script uses only the standard library (`os`, `re`, `sys`, and `datetime`).

## How to Run

1. Open the `log-monitor` folder in VS Code (or any terminal).
2. Run `log_monitor.py`. In VS Code, click the Run Python File button. In a terminal, go to the folder and run:

   ```
   python log_monitor.py
   ```

3. When asked, type an alert threshold and press Enter, or press Enter to use the default of 5.
4. Read the results in the terminal. The same report is saved to `alert_report.txt` in the same folder. It is replaced each time the script runs.

## Files

| File | Purpose |
| --- | --- |
| `log_monitor.py` | The log monitor script |
| `sample_auth.log` | Made-up sample log with 40 lines for testing |
| `alert_report.txt` | Report created by the most recent run |

## Sample Log Format

The script expects lines like this:

```
Nov 20 08:15:01 server1 sshd[1201]: Failed password for root from 203.0.113.5 port 52114 ssh2
Nov 20 08:15:09 server1 sshd[1203]: Failed password for invalid user admin from 203.0.113.5 port 52120 ssh2
```

The sample log uses made-up entries and IP addresses reserved for documentation. It does not contain real data.

## Example Output (threshold 5)

```
ALERT: 3 IP address(es) with 5 or more failed logins:
  203.0.113.5: 9 failures, last seen Nov 20 10:05:27
  198.51.100.99: 7 failures, last seen Nov 20 09:13:15
  192.0.2.77: 6 failures, last seen Nov 20 10:12:20
```

## Limitations

- It reads a static file once. It does not watch a log in real time.
- It only recognizes failed SSH password lines in the format shown above.
- The log file name is set in the script (`sample_auth.log`).

## Future Improvements

- Accept a log file path from the command line.
- Watch a log file continuously.
- Recognize more event types, such as invalid users and repeated successful logins after failures.
- Send alerts by email or message instead of only printing them.
- Map events to the MITRE ATT&CK framework (for example, T1110 brute force).

## AI Assistance

GitHub Copilot and Claude were used for suggestions, explanations, and troubleshooting. The code was tested and reviewed by the author.