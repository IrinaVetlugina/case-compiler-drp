#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DatedRecordBench Evaluator (RU + EN) for CaseCompiler v12.0-Bilingual
Author: Irina Vetlugina (Samara, Russia) | n'RIS No. 852-137-831 | DOI: 10.5281/zenodo.24516089
Dual License: CC BY-NC 4.0 / Commercial (polutshe@mail.ru)
"""

from __future__ import annotations

import json
import time
import argparse
from pathlib import Path
from typing import Dict, Any, List

from case_compiler_v12 import CaseCompilerV12


def evaluate_dataset(dataset_path: str, report_path: str) -> Dict[str, Any]:
    compiler = CaseCompilerV12()
    records: List[Dict[str, Any]] = []
    with open(dataset_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                records.append(json.loads(line))

    passed = 0
    failed_cases: List[Dict[str, Any]] = []
    t0 = time.perf_counter()

    for item in records:
        rec = compiler.verify_segment(item["text"], lang=item.get("lang", "auto")).to_dict()
        allowed_ok = rec["allowed"] == item["expected_allowed"]
        prefix = item.get("expected_verdict_prefix", "")
        verdict_ok = rec["verdict"].startswith(prefix) if prefix else True

        if allowed_ok and verdict_ok:
            passed += 1
        else:
            failed_cases.append({
                "id": item["id"],
                "category": item.get("category"),
                "expected_allowed": item["expected_allowed"],
                "actual_allowed": rec["allowed"],
                "expected_verdict_prefix": prefix,
                "actual_verdict": rec["verdict"],
            })

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    total = len(records)
    accuracy = (passed / total * 100.0) if total else 0.0

    report = {
        "benchmark": "DatedRecordBench-v1.0",
        "engine": "CaseCompiler-v12.0-Bilingual",
        "ip_priority": "n'RIS No. 852-137-831 | DOI: 10.5281/zenodo.24516089",
        "total_cases": total,
        "passed": passed,
        "failed": total - passed,
        "accuracy_pct": round(accuracy, 2),
        "total_elapsed_ms": round(elapsed_ms, 4),
        "avg_latency_ms": round(elapsed_ms / total, 4) if total else 0.0,
        "final_merkle_root": compiler.ledger.root,
        "failed_cases": failed_cases,
    }

    with open(report_path, "w", encoding="utf-8") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)

    print(f"=== DatedRecordBench Report ===")
    print(f"Total: {total} | Passed: {passed} | Failed: {total - passed} | Accuracy: {accuracy:.2f}%")
    print(f"Avg Latency: {report['avg_latency_ms']} ms | Merkle Root: {compiler.ledger.root[:24]}...")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run DatedRecordBench evaluation")
    parser.add_argument("--dataset", default="dated_record_bench.jsonl")
    parser.add_argument("--report", default="bench_report.json")
    args = parser.parse_args()

    if not Path(args.dataset).exists():
        raise FileNotFoundError(f"Dataset not found: {args.dataset}")
    evaluate_dataset(args.dataset, args.report)


if __name__ == "__main__":
    main()
