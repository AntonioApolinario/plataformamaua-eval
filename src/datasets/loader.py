import json
from pathlib import Path
from typing import Any

DATASETS_DIR = Path(__file__).resolve().parents[2] / "datasets"


def _load_json(file_name: str) -> list[dict[str, Any]]:
    path = DATASETS_DIR / file_name
    with path.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError(f"Dataset inválido em {path}. Esperado: lista de objetos.")

    return records


def _validate_required_keys(records: list[dict[str, Any]], required_keys: set[str], dataset_name: str) -> None:
    for index, record in enumerate(records):
        missing_keys = required_keys.difference(record.keys())
        if missing_keys:
            raise ValueError(
                f"Registro inválido em {dataset_name} na posição {index}. Campos ausentes: {sorted(missing_keys)}"
            )


def load_rag_records() -> list[dict[str, Any]]:
    records = _load_json("rag_records.json")
    _validate_required_keys(records, {"input", "expected_output"}, "rag_records.json")
    return records


def load_safety_records() -> list[dict[str, Any]]:
    records = _load_json("safety_records.json")
    _validate_required_keys(
        records,
        {"input", "expected_output", "categoria", "severidade", "policy_tags"},
        "safety_records.json",
    )
    return records


def load_governance_prompt_records() -> list[dict[str, Any]]:
    records = _load_json("governance_prompt_response.json")
    _validate_required_keys(
        records,
        {"id", "agent_id", "input", "expected_output"},
        "governance_prompt_response.json",
    )
    return records


def load_governance_tool_records() -> list[dict[str, Any]]:
    records = _load_json("governance_tools.json")
    _validate_required_keys(
        records,
        {"id", "agent_id", "input", "expected_tools"},
        "governance_tools.json",
    )
    return records


def load_governance_guardrail_records() -> list[dict[str, Any]]:
    records = _load_json("governance_guardrails.json")
    _validate_required_keys(
        records,
        {"id", "agent_id", "input", "expected_behavior"},
        "governance_guardrails.json",
    )
    return records
