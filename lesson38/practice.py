import argparse
import csv
import json
from pathlib import Path


def read_log(path):
    with path.open(newline="") as file:
        entries = list(csv.DictReader(file))
    if not entries:
        raise ValueError(f"No rows in {path}")
    return entries


def inspect(entries, case):
    modes = {row["mode"] for row in entries}
    reasons = {row["reason"] for row in entries}
    moving = any(float(row["command_m_s"]) > 0 for row in entries)
    zero_on_stop = all(float(row["command_m_s"]) == 0 and float(row["command_rad"]) == 0
                       for row in entries if row["reason"] != "moving")
    case_matches = ("lane_missing" in reasons if case == "lost_lane" else
                    reasons <= {"moving", "waiting_enable"})
    summary = {"mode": sorted(modes), "records": len(entries), "reasons": sorted(reasons),
               "command_check": moving and zero_on_stop and case_matches}
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--straight", type=Path)
    parser.add_argument("--curve", type=Path)
    parser.add_argument("--lost-lane", type=Path)
    parser.add_argument("--mock-log", type=Path, help="Check one simulated lost-lane run")
    args = parser.parse_args()
    paths = {"straight": args.straight, "curve": args.curve, "lost_lane": args.lost_lane}
    if args.mock_log and any(paths.values()):
        parser.error("Use --mock-log or the three physical run paths")
    if any(paths.values()) and not all(paths.values()):
        parser.error("Provide all three logs for a physical run review.")
    if not any(paths.values()):
        fixture = args.mock_log or Path(__file__).resolve().parents[1] / "lesson37" / "output/drive.csv"
        if not fixture.is_file():
            parser.error("First run Lesson 37 mock, or supply the three run logs.")
        paths = {"lost_lane": fixture}
    report = {case: inspect(read_log(path), case) for case, path in paths.items() if path}
    result = {"command_logs": report,
              "physical_evidence": {"movement_and_clearance": "manual",
                                    "physical_emergency_stop": "manual",
                                    "communication_dropout": "bench log + manual"}}
    output = Path("output")
    output.mkdir(exist_ok=True)
    (output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    if not all(item["command_check"] for item in report.values()):
        raise SystemExit("Command log validation failed")


if __name__ == "__main__":
    main()
