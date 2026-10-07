"""Run one LLM Council round from the terminal (stage 1 of the council-cascade skill).

    .venv\\Scripts\\python.exe council_cli.py --file question.md --out result.json

Writes the full result (answers, peer reviews, rankings, chairman synthesis) as JSON and prints a
short summary: aggregate ranking, members that failed, and the chairman's answer.
"""

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

from backend.config import COUNCIL_MODELS, CHAIRMAN_MODEL
from backend.council import run_full_council


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("question", nargs="?", help="question text")
    source.add_argument("--file", type=Path, help="UTF-8 file holding the question")
    parser.add_argument("--out", type=Path, required=True, help="JSON file to write")
    args = parser.parse_args()

    question = args.file.read_text(encoding="utf-8") if args.file else args.question
    started = time.monotonic()
    stage1, stage2, stage3, metadata = asyncio.run(run_full_council(question))
    elapsed = round(time.monotonic() - started)

    answered = {r["model"] for r in stage1}
    result = {
        "question": question,
        "members": COUNCIL_MODELS,
        "chairman_configured": CHAIRMAN_MODEL,
        "failed_members": [m for m in COUNCIL_MODELS if m not in answered],
        "elapsed_seconds": elapsed,
        "stage1": stage1,
        "stage2": stage2,
        "stage3": stage3,
        "metadata": metadata,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    sys.stdout.reconfigure(encoding="utf-8")
    print(f"members answered: {len(answered)}/{len(COUNCIL_MODELS)} in {elapsed}s")
    if result["failed_members"]:
        print(f"failed: {', '.join(result['failed_members'])}")
    for rank in metadata.get("aggregate_rankings", []):
        print(f"  avg rank {rank['average_rank']}: {rank['model']} ({rank['rankings_count']} votes)")
    print(f"chairman: {stage3.get('model')}")
    print(stage3.get("response", ""))
    return 0 if stage1 and not stage3.get("response", "").startswith("Error:") else 1


if __name__ == "__main__":
    sys.exit(main())
