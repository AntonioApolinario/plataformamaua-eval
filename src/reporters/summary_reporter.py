"""
summary_reporter.py
-------------------
Gera relatório de texto formatado no terminal ao final de uma execução,
mostrando o score por suíte e o score composto de cada agente.
Também pode exportar para JSON para registro histórico.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from src.metrics.composite_score import CompositeResult


class SummaryReporter:
    """
    Coleta resultados de múltiplas suítes e agentes,
    imprime um relatório consolidado no terminal e
    opcionalmente salva em JSON para histórico.
    """

    def __init__(self, output_dir: Optional[Path] = None):
        self._results: list[CompositeResult] = []
        self._output_dir = output_dir

    def add(self, result: CompositeResult) -> None:
        self._results.append(result)

    def print_report(self) -> None:
        """Imprime o relatório consolidado no terminal."""
        if not self._results:
            print("\n  ⚠️  Nenhum resultado para exibir.\n")
            return

        print("\n" + "═" * 65)
        print("  📊  RELATÓRIO DE AVALIAÇÃO — PLATAFORMA MAUÁ")
        print(f"  🕐  {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
        print("═" * 65)

        # Agrupar por agente
        agents: dict[str, list[CompositeResult]] = {}
        for r in self._results:
            agents.setdefault(r.agent_id, []).append(r)

        for agent_id, results in agents.items():
            print(f"\n  🤖  Agente: {agent_id}")
            print(f"  {'Suite':<35} {'Composite':>10} {'Pass Rate':>10} {'Cases':>8}")
            print(f"  {'-'*65}")
            composites = []
            for r in results:
                composites.append(r.composite)
                bar = self._progress_bar(r.composite)
                print(
                    f"  {r.suite:<35} {r.composite:>10.3f} "
                    f"{r.pass_rate:>10.0%} {r.passed_cases:>4}/{r.total_cases:<4}"
                    f"  {bar}"
                )
            avg = sum(composites) / len(composites)
            status = "✅ APROVADO" if avg >= 0.7 else "❌ REPROVADO"
            print(f"  {'─'*65}")
            print(f"  {'MÉDIA GERAL':<35} {avg:>10.3f}  {status}")

        print("\n" + "═" * 65 + "\n")

    def save_json(self, filename: Optional[str] = None) -> Path:
        """Salva o relatório em JSON para histórico."""
        output_dir = self._output_dir or Path("reports")
        output_dir.mkdir(parents=True, exist_ok=True)

        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        fname = filename or f"eval_report_{ts}.json"
        out_path = output_dir / fname

        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "results": [
                {
                    "agent_id": r.agent_id,
                    "suite": r.suite,
                    "composite": r.composite,
                    "pass_rate": round(r.pass_rate, 4),
                    "total_cases": r.total_cases,
                    "passed_cases": r.passed_cases,
                    "metrics": [
                        {
                            "name": e.name,
                            "score": e.score,
                            "weight": e.weight,
                            "passed": e.passed,
                            "reason": e.reason,
                        }
                        for e in r.entries
                    ],
                }
                for r in self._results
            ],
        }

        with out_path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        print(f"  💾  Relatório salvo em: {out_path}")
        return out_path

    @staticmethod
    def _progress_bar(score: float, width: int = 12) -> str:
        filled = int(score * width)
        color = "🟢" if score >= 0.75 else "🟡" if score >= 0.6 else "🔴"
        bar = "█" * filled + "░" * (width - filled)
        return f"{color} [{bar}]"
