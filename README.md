# 9:16 AI Video Pipeline (MVP)

Modular Python CLI orchestrator and unit-economics cost calculator for 9:16 Russian UGC / product-swap AI video generation.

## Features

- **4-stage pipeline orchestration** (`pipeline/orchestrator.py`):
  1. Russian TTS with explicit stress normalization (`+` markers for engines like Yandex SpeechKit / Silero).
  2. Character + product-locked 9:16 keyframe planning (`Flux Kontext` / IP-Adapter strategy).
  3. Video motion & lip-sync stage (`Kling LipSync` audio-to-video).
  4. FFmpeg 9:16 vertical assembly command generation (`720x1280`, H.264/AAC).
- **Unit-economics cost calculator** (`pipeline/cost_calculator.py`):
  - Compares 4 model presets (`hybrid_target`, `lipsync_template`, `omni_flash`, `omnihuman_v2`).
  - Calculates USD and RUB cost breakdowns and checks compliance against a configurable target RUB/min budget.
- **Dry-run mode by default** — generates a structured `run_report.json` without requiring live API keys.

## Requirements

- Python 3.10+ (standard library only, zero external dependencies).
- Optional for live execution: `FAL_KEY` and `TTS_API_KEY` environment variables, plus local `ffmpeg`.

## Usage

Compare cost per minute across presets:

```bash
python cli.py compare --duration 60 --rate 92
```

Run the pipeline in dry-run mode:

```bash
python cli.py run --script "Сыворотка с быстрой доставкой за один день." --preset hybrid_target --rate 92 --output output
```

Pass `--live` to switch stages to `ready_for_api` / `ready_for_exec` when API keys are configured.

## Tests

```bash
python -m unittest discover -s tests -v
```
