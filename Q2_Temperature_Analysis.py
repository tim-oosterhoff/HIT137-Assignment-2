"""
Question 2 - Temperature Data Analysis

This program processes ALL .csv files inside a folder named "temperatures"
(next to this script). Each CSV represents one year of data for multiple stations.

Outputs (saved next to this script):
- average_temp.txt
- largest_temp_range_station.txt
- temperature_stability_stations.txt

Notes:
- Missing values (NaN) are ignored in all calculations.
- Australian seasons:
  Summer (Dec–Feb), Autumn (Mar–May), Winter (Jun–Aug), Spring (Sep–Nov)
"""

from __future__ import annotations

import csv
import glob
import math
import statistics
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple


# Folder where this .py file is located (important for double-click on Windows)
BASE_DIR = Path(__file__).resolve().parent

# Inputs
TEMPS_FOLDER = BASE_DIR / "temperatures"
ZIP_FALLBACK = BASE_DIR / "temperatures.zip"

# Outputs
AVERAGE_OUT = BASE_DIR / "average_temp.txt"
RANGE_OUT = BASE_DIR / "largest_temp_range_station.txt"
STABILITY_OUT = BASE_DIR / "temperature_stability_stations.txt"

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

SEASONS = {
    "Summer": ["December", "January", "February"],
    "Autumn": ["March", "April", "May"],
    "Winter": ["June", "July", "August"],
    "Spring": ["September", "October", "November"],
}


@dataclass
class StationStats:
    name: str
    min_temp: float = math.inf
    max_temp: float = -math.inf
    values: List[float] = field(default_factory=list)

    def update(self, vals: List[float]) -> None:
        if not vals:
            return
        self.min_temp = min(self.min_temp, min(vals))
        self.max_temp = max(self.max_temp, max(vals))
        self.values.extend(vals)


def safe_float(value: str) -> Tuple[bool, float]:
    """
    Convert a value to float, returning (True, float) for valid numbers.
    Returns (False, NaN) for missing/NaN/blank.
    """
    if value is None:
        return False, math.nan
    s = str(value).strip()
    if s == "" or s.lower() == "nan":
        return False, math.nan
    try:
        v = float(s)
    except ValueError:
        return False, math.nan
    if math.isnan(v):
        return False, math.nan
    return True, v


def ensure_temperatures_folder() -> None:
    """
    Ensure the 'temperatures' folder exists next to the script.
    If missing but a 'temperatures.zip' exists, extract it.
    """
    if TEMPS_FOLDER.exists() and TEMPS_FOLDER.is_dir():
        return

    if ZIP_FALLBACK.exists():
        TEMPS_FOLDER.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ZIP_FALLBACK, "r") as zf:
            zf.extractall(TEMPS_FOLDER)
        return

    raise FileNotFoundError(
        "Couldn't find a 'temperatures' folder next to this script.\n"
        "Make sure you have: \n"
        f"  {TEMPS_FOLDER}\n"
        "containing the CSV files (or provide temperatures.zip next to the script)."
    )


def find_csv_files() -> List[Path]:
    pattern = str(TEMPS_FOLDER / "*.csv")
    return [Path(p) for p in sorted(glob.glob(pattern))]


def check_required_columns(headers: List[str], file_name: str) -> None:
    required = {"STATION_NAME", "STN_ID", *MONTHS}
    missing = required - set(headers)
    if missing:
        raise KeyError(f"{file_name} is missing columns: {sorted(missing)}")


def compute_seasonal_averages(csv_files: List[Path]) -> Dict[str, float]:
    totals = {season: 0.0 for season in SEASONS}
    counts = {season: 0 for season in SEASONS}

    for fp in csv_files:
        with fp.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                raise ValueError(f"{fp.name} has no header row.")
            check_required_columns(reader.fieldnames, fp.name)

            for row in reader:
                for season, months in SEASONS.items():
                    for m in months:
                        ok, v = safe_float(row.get(m, ""))
                        if ok:
                            totals[season] += v
                            counts[season] += 1

    avgs: Dict[str, float] = {}
    for season in SEASONS:
        avgs[season] = totals[season] / counts[season] if counts[season] else math.nan
    return avgs


def compute_station_stats(csv_files: List[Path]) -> Dict[int, StationStats]:
    stations: Dict[int, StationStats] = {}

    for fp in csv_files:
        with fp.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                raise ValueError(f"{fp.name} has no header row.")
            check_required_columns(reader.fieldnames, fp.name)

            for row in reader:
                stn_id_ok, stn_id_val = safe_float(row.get("STN_ID", ""))
                if not stn_id_ok:
                    continue
                stn_id = int(stn_id_val)

                name = str(row.get("STATION_NAME", "")).strip() or f"Station {stn_id}"

                vals: List[float] = []
                for m in MONTHS:
                    ok, v = safe_float(row.get(m, ""))
                    if ok:
                        vals.append(v)

                if stn_id not in stations:
                    stations[stn_id] = StationStats(name=name)
                else:
                    stations[stn_id].name = name  # keep latest name

                stations[stn_id].update(vals)

    return stations


def write_seasonal_averages(avgs: Dict[str, float]) -> None:
    lines = []
    for season in ["Summer", "Autumn", "Winter", "Spring"]:
        v = avgs.get(season, math.nan)
        if math.isnan(v):
            lines.append(f"{season}: N/A")
        else:
            lines.append(f"{season}: {v:.1f}°C")
    AVERAGE_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_largest_range(stations: Dict[int, StationStats]) -> None:
    rows: List[Tuple[str, float, float, float]] = []
    for st in stations.values():
        if not st.values:
            continue
        r = st.max_temp - st.min_temp
        rows.append((st.name, r, st.max_temp, st.min_temp))

    if not rows:
        RANGE_OUT.write_text("No station data found.\n", encoding="utf-8")
        return

    max_range = max(r for _, r, _, _ in rows)
    tol = 1e-9
    top = [x for x in rows if abs(x[1] - max_range) <= tol]

    lines = []
    for name, r, mx, mn in sorted(top, key=lambda x: x[0]):
        lines.append(f"{name}: Range {r:.1f}°C (Max: {mx:.1f}°C, Min: {mn:.1f}°C)")
    RANGE_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_stability(stations: Dict[int, StationStats]) -> None:
    stdevs: List[Tuple[str, float]] = []
    for st in stations.values():
        if len(st.values) < 2:
            continue
        sd = statistics.pstdev(st.values)  # population stdev
        stdevs.append((st.name, sd))

    if not stdevs:
        STABILITY_OUT.write_text("Not enough data to calculate standard deviation.\n", encoding="utf-8")
        return

    min_sd = min(sd for _, sd in stdevs)
    max_sd = max(sd for _, sd in stdevs)
    tol = 1e-12

    most_stable = sorted([x for x in stdevs if abs(x[1] - min_sd) <= tol], key=lambda x: x[0])
    most_variable = sorted([x for x in stdevs if abs(x[1] - max_sd) <= tol], key=lambda x: x[0])

    lines: List[str] = []
    lines.append("Most Stable:")
    for name, sd in most_stable:
        lines.append(f"  {name}: StdDev {sd:.1f}°C")

    lines.append("")
    lines.append("Most Variable:")
    for name, sd in most_variable:
        lines.append(f"  {name}: StdDev {sd:.1f}°C")

    STABILITY_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")



def main() -> None:
    try:
        ensure_temperatures_folder()
        csv_files = find_csv_files()

        if not csv_files:
            raise FileNotFoundError("No .csv files found inside the 'temperatures' folder.")

        avgs = compute_seasonal_averages(csv_files)
        write_seasonal_averages(avgs)

        stations = compute_station_stats(csv_files)
        write_largest_range(stations)
        write_stability(stations)

        print("Created:")
        print(f"  {AVERAGE_OUT.name}")
        print(f"  {RANGE_OUT.name}")
        print(f"  {STABILITY_OUT.name}")
    except Exception as e:
        err = f"ERROR: {e}"
        print(err)
if __name__ == "__main__":
    main()
