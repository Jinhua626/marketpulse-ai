"""Run one local policy event or a bounded evaluation, explicitly opt in to live calls."""
import argparse
import json
from pathlib import Path
import sys
from collections import Counter
from statistics import median

from .grok_policy import GrokPolicyError, analyze, prepare_event, validate_analysis


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="A policy event JSON or labeled fixture array")
    parser.add_argument("--live", action="store_true", help="Make billable xAI requests")
    parser.add_argument("--limit", type=int, default=3, help="Maximum cases (1-20)")
    args = parser.parse_args(argv)
    if not 1 <= args.limit <= 20:
        parser.error("--limit must be between 1 and 20")
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        cases = data if isinstance(data, list) else [{"event": data}]
        if not cases:
            raise GrokPolicyError("No cases")
        records = []
        for case in cases[:args.limit]:
            event = case["event"]
            record = {"id": case.get("id", "single"), "expected_stage": case.get("expected_stage")}
            try:
                if args.live:
                    record.update(analyze(event))
                    if record["expected_stage"] is not None:
                        record["stage_match"] = record["analysis"]["stage"] == record["expected_stage"]
                else:
                    record.update(mode="offline_input_preview", input=prepare_event(event))
                    if "reference_output" in case:
                        record["reference_output"] = validate_analysis(case["reference_output"], record["input"])
            except GrokPolicyError as exc:
                record["error"] = str(exc)
            records.append(record)
        scored = [r for r in records if "stage_match" in r]
        report = {"mode": "live" if args.live else "offline_input_preview",
                  "attempted": len(records), "errors": sum("error" in r for r in records),
                  "scored": len(scored), "stage_correct": sum(r["stage_match"] for r in scored),
                  "records": records}
        if args.live:
            labeled = [r for r in records if r["expected_stage"] is not None]
            successful = [r for r in records if "analysis" in r]
            report["labeled_attempted"] = len(labeled)
            report["end_to_end_accuracy"] = (sum(r.get("stage_match", False) for r in labeled)
                                             / len(labeled) if labeled else None)
            report["valid_output_rate"] = len(successful) / len(records)
            report["median_latency_ms"] = median(r["latency_ms"] for r in successful) if successful else None
            report["confusion"] = [
                {"expected": expected, "actual": actual, "count": count}
                for (expected, actual), count in sorted(Counter(
                    (r["expected_stage"], r.get("analysis", {}).get("stage", "error"))
                    for r in labeled).items())
            ]
            report["reported_usage_totals"] = {
                k: sum(r["usage"][k] for r in successful if k in r["usage"])
                for k in ("input_tokens", "output_tokens", "total_tokens")
                if any(k in r["usage"] for r in successful)
            }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return int(bool(report["errors"]) or any(not r["stage_match"] for r in scored))
    except (OSError, ValueError, TypeError, KeyError, GrokPolicyError):
        print("Invalid input or fixture format", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
