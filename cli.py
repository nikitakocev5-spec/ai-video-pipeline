"""CLI entry point for the 9:16 Russian AI Video Pipeline MVP."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from pipeline.cost_calculator import compare_all_presets
from pipeline.orchestrator import VideoJobConfig, run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="9:16 Russian AI Video Generation & Cost Calculator MVP"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    cmp_p = sub.add_parser("compare", help="Compare cost per minute across AI video presets")
    cmp_p.add_argument("--duration", type=float, default=60.0, help="Video duration in seconds")
    cmp_p.add_argument("--rate", type=float, default=92.0, help="USD to RUB exchange rate")

    run_p = sub.add_parser("run", help="Run (or dry-run) the 4-stage 9:16 video pipeline")
    run_p.add_argument("--script", required=True, help="Russian voiceover script")
    run_p.add_argument("--person", default="assets/person_ref.jpg", help="Person reference image")
    run_p.add_argument("--product", default="assets/product_ref.png", help="Product reference image")
    run_p.add_argument("--preset", default="hybrid_target", help="Pipeline preset key")
    run_p.add_argument("--rate", type=float, default=92.0, help="USD to RUB exchange rate")
    run_p.add_argument("--output", default="output", help="Output directory")
    run_p.add_argument("--live", action="store_true", help="Disable dry-run simulation mode")

    args = parser.parse_args()

    if args.command == "compare":
        rows = compare_all_presets(duration_sec=args.duration, usd_to_rub=args.rate)
        print(json.dumps([asdict(r) for r in rows], ensure_ascii=False, indent=2))
    elif args.command == "run":
        cfg = VideoJobConfig(
            script_ru=args.script,
            person_ref_image=args.person,
            product_ref_image=args.product,
            preset=args.preset,
            usd_to_rub=args.rate,
            output_dir=args.output,
            dry_run=not args.live,
        )
        report = run_pipeline(cfg)
        print(json.dumps(asdict(report), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
