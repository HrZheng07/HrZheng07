"""Hang the picture that belongs to the current hour in Beijing.

usage: python now.py USER [HH:MM]
"""
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone

HOURS = (("05:00", "dawn"), ("10:00", "noon"), ("16:30", "dusk"), ("19:00", "night"))


def picture(clock):
    name = "night"  # after midnight it is still last night
    for start, candidate in HOURS:
        if clock >= start:
            name = candidate
    return name


if __name__ == "__main__":
    beijing = datetime.now(timezone.utc) + timedelta(hours=8)
    clock = sys.argv[2] if len(sys.argv) > 2 else beijing.strftime("%H:%M")
    name = picture(clock)
    if name == "night":
        # fresh lanterns; if GitHub cannot be read, last night's picture stays up
        subprocess.run([sys.executable, "night.py", sys.argv[1], "assets/night.webp", "assets/night.svg"], check=False)
    shutil.copyfile(f"assets/{name}.svg", "assets/now.svg")
    print(clock, name)
