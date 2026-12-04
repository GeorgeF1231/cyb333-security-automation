import os
import re
import sys
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_auth.log")

# Matches a failed SSH login and captures the time, username, and IP address.
FAILED_PATTERN = re.compile(
    r"^(\w{3}\s+\d+\s[\d:]{8}) \S+ sshd\[\d+\]: "
    r"Failed password for (?:invalid user )?(\S+) "
    r"from (\d{1,3}(?:\.\d{1,3}){3}) port \d+"
)

def read_log(path):
    """Read the log file and return a list of lines, or None if there is a problem."""
    try:
        with open(path, "r") as log:
            lines = log.readlines()
    except FileNotFoundError:
        print(f"Error: file '{path}' was not found.")
        return None
    except PermissionError:
        print(f"Error: no permission to read '{path}'.")
        return None

    if not lines:
        print(f"Error: '{path}' is empty.")
        return None

    return lines

def parse_line(line):
    """Return a dictionary with time, user, and ip for a failed login line.
    Return None for any other line."""
    match = FAILED_PATTERN.match(line.strip())
    if match is None:
        return None
    return {"time": match.group(1), "user": match.group(2), "ip": match.group(3)}

def summarize_failures(failed):
    """Group failed logins by IP address.
    Return a dictionary: IP -> count, usernames tried, first time, last time."""
    summary = {}
    for entry in failed:
        ip = entry["ip"]
        if ip not in summary:
            summary[ip] = {
                "count": 0,
                "users": set(),
                "first": entry["time"],
                "last": entry["time"],
            }
        summary[ip]["count"] += 1
        summary[ip]["users"].add(entry["user"])
        summary[ip]["last"] = entry["time"]
    return summary

DEFAULT_THRESHOLD = 5
REPORT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "alert_report.txt")

def get_threshold():
    """Ask the user for an alert threshold. Press Enter to use the default."""
    while True:
        answer = input(f"Enter alert threshold (press Enter for {DEFAULT_THRESHOLD}): ").strip()
        if answer == "":
            return DEFAULT_THRESHOLD
        try:
            value = int(answer)
        except ValueError:
            print("Error: please enter a whole number.")
            continue
        if value < 1:
            print("Error: the threshold must be at least 1.")
            continue
        return value

def find_alerts(summary, threshold):
    """Return the IPs with failures at or above the threshold, highest count first."""
    alerts = []
    for ip, info in summary.items():
        if info["count"] >= threshold:
            alerts.append((ip, info))
    alerts.sort(key=lambda item: item[1]["count"], reverse=True)
    return alerts

def build_report(total_lines, failed_count, summary, threshold, alerts):
    """Build the report as a list of text lines."""
    report = []
    report.append("Log Monitor Report")
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"Log file: {LOG_FILE}")
    report.append(f"Lines read: {total_lines}")
    report.append(f"Failed logins found: {failed_count}")
    report.append(f"Other lines ignored: {total_lines - failed_count}")
    report.append(f"Alert threshold: {threshold}")
    report.append("")
    report.append("Failed logins by IP address:")
    # Sort by failure count, highest first.
    for ip, info in sorted(summary.items(), key=lambda item: item[1]["count"], reverse=True):
        users = ", ".join(sorted(info["users"]))
        report.append(f"{ip}: {info['count']} failures | users: {users} | first: {info['first']} | last: {info['last']}")
    report.append("")
    if not alerts:
        report.append(f"No IP addresses reached {threshold} failed logins.")
    else:
        report.append(f"ALERT: {len(alerts)} IP address(es) with {threshold} or more failed logins:")
        for ip, info in alerts:
            report.append(f"  {ip}: {info['count']} failures, last seen {info['last']}")
    return report

def save_report(path, report):
    """Write the report lines to a text file. Return True if it worked."""
    try:
        with open(path, "w") as file:
            file.write("\n".join(report) + "\n")
    except OSError as error:
        print(f"Error: could not save the report: {error}")
        return False
    return True

def main():
    lines = read_log(LOG_FILE)
    if lines is None:
        sys.exit(1)

    failed = []
    for line in lines:
        entry = parse_line(line)
        if entry is not None:
            failed.append(entry)

    summary = summarize_failures(failed)
    threshold = get_threshold()
    alerts = find_alerts(summary, threshold)

    report = build_report(len(lines), len(failed), summary, threshold, alerts)
    print()
    for line in report:
        print(line)

    if save_report(REPORT_FILE, report):
        print()
        print(f"Report saved to {REPORT_FILE}")

if __name__ == "__main__":
    main()