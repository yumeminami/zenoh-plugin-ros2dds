import subprocess
import sys
import time


def main():
    i = 0
    while True:
        i += 1
        print(f"subscriber restart {i}", flush=True)
        subprocess.run(
            [sys.executable, "/repro/scripts/subscriber_once.py", "--seconds", "2.0"],
            check=False,
        )
        time.sleep(0.25)


if __name__ == "__main__":
    main()
