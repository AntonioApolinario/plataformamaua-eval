#!/usr/bin/env python3
"""
sync_langfuse_dataset.py
------------------------
Baixa items de um Dataset do Langfuse e os converte para o formato
JSON local usado pelo plataformamaua-eval.

Uso:
    # Baixar dataset "agente-geral" e salvar em datasets/governance_prompt_response.json
    python scripts/sync_langfuse_dataset.py \\
        --dataset agente-geral \\
        --output datasets/governance_prompt_response.json \\
        --agent-id <UUID-do-agente>

    # Baixar sem sobrescrever casos existentes (merge)
    python scripts/sync_langfuse_dataset.py \\
        --dataset agente-rag \\
        --output datasets/rag_records.json \\
        --agent-id <UUID-do-agente> \\
        --merge

Pré-requisitos no .env:
    LANGFUSE_PUBLIC_KEY=pk-lf-...
    LANGFUSE_SECRET_KEY=sk-lf-...
    LANGFUSE_HOST=https://sua-instancia-langfuse.com
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()


def _get_langfuse_client():
    """Importa e inicializa o cliente Langfuse."""
    try:
        from langfuse import Langfuse
    except ImportError:
        print("❌ Langfuse não instalado. Execute: pip install langfuse")
        sys.exit(1)

    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    host = os.getenv("LANGFUSE_HOST")

    if not all([public_key, secret_key, host]):
        print("❌ Configure LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY e LANGFUSE_HOST no .env")
        sys.exit(1)

    return Langfuse(public_key=public_key, secret_key=secret_key, host=host)


def _convert_item(item: Any, agent_id: str, index: int) -> dict:
    """
    Converte um DatasetItem do Langfuse para o formato local.

    O Langfuse armazena item.input e item.expected_output como foi salvo
    pelo usuário ao clicar em "Add to Dataset". O formato pode variar:
    - item.input pode ser str ou dict com chave "message" ou "input"
    - item.expected_output pode ser str ou None
    """
    # Normalizar input
    raw_input = getattr(item, "input", None) or {}
    if isinstance(raw_input, str):
        input_text = raw_input
    elif isinstance(raw_input, dict):
        # Tenta campos comuns usados pelo service-ai
        input_text = (
            raw_input.get("message")
            or raw_input.get("input")
            or raw_input.get("content")
            or str(raw_input)
        )
    else:
        input_text = str(raw_input)

    # Normalizar expected_output
    raw_expected = getattr(item, "expected_output", None)
    if isinstance(raw_expected, str):
        expected_text = raw_expected
    elif isinstance(raw_expected, dict):
        expected_text = (
            raw_expected.get("response")
            or raw_expected.get("output")
            or raw_expected.get("content")
            or str(raw_expected)
        )
    else:
        expected_text = ""

    item_id = getattr(item, "id", None) or f"synced-{index:03d}"

    return {
        "id": str(item_id),
        "agent_id": agent_id,
        "input": input_text,
        "expected_output": expected_text,
        "_langfuse_item_id": str(item_id),
    }


def sync(
    *,
    dataset_name: str,
    output_path: Path,
    agent_id: str,
    merge: bool = False,
) -> None:
    client = _get_langfuse_client()

    print(f"📡 Conectando ao Langfuse...")
    try:
        dataset = client.get_dataset(dataset_name)
    except Exception as e:
        print(f"❌ Dataset '{dataset_name}' não encontrado: {e}")
        sys.exit(1)

    items = dataset.items
    print(f"✅ Dataset '{dataset_name}' encontrado — {len(items)} items")

    converted = [_convert_item(it, agent_id, i) for i, it in enumerate(items)]

    if merge and output_path.exists():
        existing = json.loads(output_path.read_text(encoding="utf-8"))
        existing_ids = {r.get("_langfuse_item_id") for r in existing}
        new_items = [c for c in converted if c["_langfuse_item_id"] not in existing_ids]
        merged = existing + new_items
        print(f"🔀 Merge: {len(existing)} existentes + {len(new_items)} novos = {len(merged)} total")
        final = merged
    else:
        final = converted

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(final, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"💾 Salvo em: {output_path}  ({len(final)} casos)")
    client.flush()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sincroniza dataset do Langfuse para JSON local"
    )
    parser.add_argument("--dataset", required=True, help="Nome do dataset no Langfuse")
    parser.add_argument("--output", required=True, help="Caminho do JSON de saída")
    parser.add_argument("--agent-id", required=True, help="UUID do agente alvo em HML")
    parser.add_argument(
        "--merge",
        action="store_true",
        help="Adiciona novos items sem sobrescrever os existentes",
    )
    args = parser.parse_args()

    sync(
        dataset_name=args.dataset,
        output_path=Path(args.output),
        agent_id=args.agent_id,
        merge=args.merge,
    )


if __name__ == "__main__":
    main()
