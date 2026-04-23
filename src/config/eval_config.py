import json
from pathlib import Path
from typing import Any

from src.config.settings import get_settings

DEFAULT_JUDGE_MODEL = "openai/gpt-4o-mini"
DEFAULT_THRESHOLDS_FILE = (
    Path(__file__).resolve().parents[2] / "config" / "thresholds" / "phase1.json"
)


def get_judge_model() -> str:
    settings = get_settings()
    return settings.eval_judge_model or DEFAULT_JUDGE_MODEL


def _resolve_thresholds_file() -> Path:
    settings = get_settings()
    if settings.eval_thresholds_file:
        return Path(settings.eval_thresholds_file)
    return DEFAULT_THRESHOLDS_FILE


def _load_thresholds_file() -> dict[str, Any]:
    thresholds_file = _resolve_thresholds_file()
    if not thresholds_file.exists():
        return {}

    with thresholds_file.open("r", encoding="utf-8") as file:
        return json.load(file)


def _get_thresholds_dict() -> dict[str, float]:
    """
    Suporta dois formatos:
    - Flat (phase1.json):       {"answer_relevancy": 0.7, ...}
    - Aninhado (governance_v2): {"thresholds": {"answer_relevancy": 0.75, ...}, ...}
    """
    data = _load_thresholds_file()
    if "thresholds" in data and isinstance(data["thresholds"], dict):
        return data["thresholds"]
    # Remove chaves de controle (_comment, composite_weights, gate, severity)
    return {k: v for k, v in data.items() if not k.startswith("_") and isinstance(v, (int, float))}


def get_threshold(metric_name: str, default: float) -> float:
    value = _get_thresholds_dict().get(metric_name, default)
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def get_composite_weights() -> dict[str, float]:
    """Retorna os pesos para o score composto (governance_v2 only)."""
    data = _load_thresholds_file()
    weights = data.get("composite_weights", {})
    return {k: float(v) for k, v in weights.items()}


def get_gate_config() -> dict[str, float]:
    """Retorna a configuração de gates (bloqueio de deploy)."""
    data = _load_thresholds_file()
    return data.get("gate", {"min_composite_to_pass": 0.70})
