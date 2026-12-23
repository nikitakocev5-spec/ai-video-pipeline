"""Unit-economics and pipeline cost calculator for 9:16 Russian AI video generation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class ModelPreset:
    key: str
    name: str
    description: str
    tts_usd_per_min: float
    keyframe_usd_per_min: float
    video_lipsync_usd_per_min: float
    logo_fidelity: str
    russian_lipsync_quality: str


PRESETS: Dict[str, ModelPreset] = {
    "hybrid_target": ModelPreset(
        key="hybrid_target",
        name="Hybrid Pipeline (Flux Kontext + Kling LipSync + RU TTS)",
        description=(
            "1) Ключевые кадры 9:16 с точной фиксацией лица и товара (Flux Kontext / IP-Adapter); "
            "2) Озвучка на русском с расстановкой ударений (Yandex SpeechKit / ElevenLabs); "
            "3) Оживление и липсинк через Kling LipSync + короткие I2V-перебивки."
        ),
        tts_usd_per_min=0.12,
        keyframe_usd_per_min=0.18,
        video_lipsync_usd_per_min=0.95,
        logo_fidelity="Высокая (товар фиксируется на ключевом кадре + маска/композитинг)",
        russian_lipsync_quality="Высокая (ударения контролируются до генерации аудио)",
    ),
    "lipsync_template": ModelPreset(
        key="lipsync_template",
        name="Ultra-Budget Talking Head (Base 9:16 Video + Kling LipSync)",
        description=(
            "Замена товара и персонажа на эталонном 9:16 шаблоне + Kling LipSync ($0.014 / 5 сек) "
            "+ RU TTS. Идеально для массовых UGC-роликов."
        ),
        tts_usd_per_min=0.12,
        keyframe_usd_per_min=0.15,
        video_lipsync_usd_per_min=0.17,
        logo_fidelity="Максимальная (статичный/трекинг-композитинг товара)",
        russian_lipsync_quality="Высокая (чистый русский без акцента)",
    ),
    "omni_flash": ModelPreset(
        key="omni_flash",
        name="Gemini Omni 1.2 Flash (End-to-End 720p)",
        description="Прямая сквозная генерация видео и аудио в одной модели (720p, ~$0.0695/сек).",
        tts_usd_per_min=0.0,
        keyframe_usd_per_min=0.05,
        video_lipsync_usd_per_min=4.17,
        logo_fidelity="Средне-высокая (возможны микроискажения мелких шрифтов на динамике)",
        russian_lipsync_quality="Высокая, но сложнее точечно править ударения без перегенерации",
    ),
    "omnihuman_v2": ModelPreset(
        key="omnihuman_v2",
        name="ByteDance OmniHuman 2.0 (720p Avatar)",
        description="Генерация говорящего аватара по 1 фото и аудио (~$0.08/сек).",
        tts_usd_per_min=0.12,
        keyframe_usd_per_min=0.05,
        video_lipsync_usd_per_min=4.80,
        logo_fidelity="Средняя (хорошо держит лицо, но хуже держит текст на товаре в движении)",
        russian_lipsync_quality="Отличная мимика и жестикуляция",
    ),
}


@dataclass(frozen=True)
class CostBreakdown:
    preset_key: str
    preset_name: str
    duration_sec: float
    usd_to_rub: float
    tts_rub: float
    keyframe_rub: float
    video_lipsync_rub: float
    total_usd: float
    total_rub: float
    rub_per_min: float
    within_target_120_rub: bool


def calculate_cost(
    preset_key: str,
    duration_sec: float = 60.0,
    usd_to_rub: float = 92.0,
    target_rub_per_min: float = 120.0,
) -> CostBreakdown:
    if preset_key not in PRESETS:
        raise ValueError(f"Unknown preset '{preset_key}'. Available: {', '.join(PRESETS)}")
    if duration_sec <= 0:
        raise ValueError("duration_sec must be positive")
    if usd_to_rub <= 0:
        raise ValueError("usd_to_rub must be positive")

    preset = PRESETS[preset_key]
    minutes = duration_sec / 60.0

    tts_usd = preset.tts_usd_per_min * minutes
    keyframe_usd = preset.keyframe_usd_per_min * minutes
    video_usd = preset.video_lipsync_usd_per_min * minutes
    total_usd = tts_usd + keyframe_usd + video_usd
    total_rub = total_usd * usd_to_rub
    rub_per_min = (total_rub / minutes) if minutes > 0 else 0.0

    return CostBreakdown(
        preset_key=preset.key,
        preset_name=preset.name,
        duration_sec=duration_sec,
        usd_to_rub=usd_to_rub,
        tts_rub=round(tts_usd * usd_to_rub, 2),
        keyframe_rub=round(keyframe_usd * usd_to_rub, 2),
        video_lipsync_rub=round(video_usd * usd_to_rub, 2),
        total_usd=round(total_usd, 4),
        total_rub=round(total_rub, 2),
        rub_per_min=round(rub_per_min, 2),
        within_target_120_rub=rub_per_min <= target_rub_per_min,
    )


def compare_all_presets(
    duration_sec: float = 60.0,
    usd_to_rub: float = 92.0,
) -> List[CostBreakdown]:
    return [
        calculate_cost(key, duration_sec=duration_sec, usd_to_rub=usd_to_rub)
        for key in PRESETS
    ]
