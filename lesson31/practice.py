import json
from pathlib import Path
import sys

import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "lesson30"))
from closed_loop import FAULT_END, FAULT_START, run
from reporting import save_records


def acceptance(scenario, rows):
    reasons = {row["reason"] for row in rows}
    if scenario in ("straight", "curve"):
        settled = [abs(row["error_m"]) for row in rows if row["time_s"] >= 3.0]
        return max(settled) < 0.17 and rows[-1]["x_m"] > 4.0
    if scenario in ("lost_lane", "drop_frames"):
        expected = "lane_missing" if scenario == "lost_lane" else "lane_stale"
        parked = [row for row in rows if FAULT_START + 1.2 <= row["time_s"] < FAULT_END]
        return (expected in reasons and max(row["speed_m_s"] for row in parked) < 0.01
                and rows[-1]["speed_m_s"] > 0.45)
    if scenario == "delay":
        return "lane_stale" in reasons and max(row["speed_m_s"] for row in rows) == 0.0
    return ({"obstacle_slow", "obstacle_stop"} <= reasons
            and rows[-1]["speed_m_s"] < 0.01 and min(row["obstacle_m"] for row in rows) > 0.20)


def main():
    output = Path("output")
    summary = []
    for scenario in ("straight", "curve", "lost_lane", "drop_frames", "delay", "obstacle"):
        rows, example = run(scenario)
        save_records(output, scenario, rows, example)
        result = {"scenario": scenario, "passed": acceptance(scenario, rows),
                  "p95_error_m": round(float(np.quantile([abs(r["error_m"]) for r in rows], 0.95)), 3),
                  "final_speed_m_s": round(rows[-1]["speed_m_s"], 3),
                  "final_x_m": round(rows[-1]["x_m"], 3),
                  "reasons": sorted({row["reason"] for row in rows})}
        summary.append(result)
        print(result)
    (output / "report.json").write_text(json.dumps(summary, indent=2) + "\n")
    if not all(result["passed"] for result in summary):
        raise SystemExit("A scenario failed; inspect output/report.json and per-scenario CSVs")


if __name__ == "__main__":
    main()
