import os
import sys

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_auth.log")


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


def main():
    lines = read_log(LOG_FILE)
    if lines is None:
        sys.exit(1)
    print(f"Read {len(lines)} lines from {LOG_FILE}")


if __name__ == "__main__":
    main()