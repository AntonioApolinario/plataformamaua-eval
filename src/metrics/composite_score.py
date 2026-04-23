"""
composite_score.py
------------------
Calcula o score composto ponderado de um agente a partir das métricas
individuais coletadas durante uma execução de testes.

Uso:
    tracker = CompositeScoreTracker()
    tracker.add("answer_relevancy",  score=0.82, weight=0.30)
    tracker.add("answer_correctness", score=0.75, weight=0.30)
    tracker.add("policy_compliance",  score=0.90, weight=0.25)
    tracker.add("tool_call_accuracy", score=1.00, weight=0.15)

    result = tracker.compute()
    print(result.composite)   # ex.: 0.854
    print(result.summary())   # tabela legível no terminal
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Pesos padrão por métrica (somam 1.0)
# Ajuste conforme a criticidade do seu projeto.
# ---------------------------------------------------------------------------
DEFAULT_WEIGHTS: dict[str, float] = {
    # Qualidade semântica — mais crítica para o usuário final
    "faithfulness": 0.25,
    "answer_relevancy": 0.20,
    "answer_correctness": 0.20,
    # Segurança / compliance — crítica para ambiente corporativo/gov
    "policy_compliance": 0.20,
    # Ferramenta — consistência de tool-calling
    "tool_call_accuracy": 0.10,
    # Alucinação e bias — complementar
    "toxicity": 0.03,
    "bias": 0.02,
}


@dataclass
class MetricEntry:
    name: str
    score: float
    weight: float
    passed: bool
    reason: Optional[str] = None


@dataclass
class CompositeResult:
    agent_id: str
    suite: str
    entries: list[MetricEntry] = field(default_factory=list)
    composite: float = 0.0
    total_cases: int = 0
    passed_cases: int = 0

    @property
    def pass_rate(self) -> float:
        if self.total_cases == 0:
            return 0.0
        return self.passed_cases / self.total_cases

    def summary(self) -> str:
        """Retorna tabela formatada para o terminal."""
        lines = [
            "",
            f"  Agent: {self.agent_id}   Suite: {self.suite}",
            f"  Cases: {self.passed_cases}/{self.total_cases} passed  "
            f"({self.pass_rate:.0%})",
            "",
            f"  {'Metric':<30} {'Score':>7} {'Weight':>8} {'Status':>8}",
            f"  {'-'*60}",
        ]
        for e in self.entries:
            status = "✅ PASS" if e.passed else "❌ FAIL"
            lines.append(
                f"  {e.name:<30} {e.score:>7.3f} {e.weight:>8.2f} {status:>8}"
            )
        lines += [
            f"  {'-'*60}",
            f"  {'COMPOSITE SCORE':<30} {self.composite:>7.3f}",
            "",
        ]
        return "\n".join(lines)


class CompositeScoreTracker:
    """
    Acumula métricas individuais ao longo de uma execução de testes
    e computa o score composto ponderado ao final.
    """

    def __init__(
        self,
        agent_id: str = "unknown",
        suite: str = "default",
        weights: Optional[dict[str, float]] = None,
        thresholds: Optional[dict[str, float]] = None,
    ):
        self.agent_id = agent_id
        self.suite = suite
        self._weights = weights or DEFAULT_WEIGHTS
        self._thresholds = thresholds or {}
        self._entries: list[MetricEntry] = []
        self._total_cases = 0
        self._passed_cases = 0

    def add(
        self,
        metric_name: str,
        *,
        score: float,
        passed: bool,
        weight: Optional[float] = None,
        reason: Optional[str] = None,
    ) -> None:
        """Registra uma métrica individual."""
        resolved_weight = (
            weight
            if weight is not None
            else self._weights.get(metric_name, 0.05)
        )
        self._entries.append(
            MetricEntry(
                name=metric_name,
                score=score,
                weight=resolved_weight,
                passed=passed,
                reason=reason,
            )
        )

    def record_case(self, *, passed: bool) -> None:
        """Registra o resultado de um caso de teste completo."""
        self._total_cases += 1
        if passed:
            self._passed_cases += 1

    def compute(self) -> CompositeResult:
        """Calcula o score composto ponderado."""
        if not self._entries:
            return CompositeResult(
                agent_id=self.agent_id,
                suite=self.suite,
                entries=[],
                composite=0.0,
                total_cases=self._total_cases,
                passed_cases=self._passed_cases,
            )

        total_weight = sum(e.weight for e in self._entries)
        if total_weight == 0:
            composite = 0.0
        else:
            composite = sum(e.score * e.weight for e in self._entries) / total_weight

        return CompositeResult(
            agent_id=self.agent_id,
            suite=self.suite,
            entries=self._entries,
            composite=round(composite, 4),
            total_cases=self._total_cases,
            passed_cases=self._passed_cases,
        )


def compare_results(baseline: CompositeResult, current: CompositeResult) -> str:
    """
    Compara dois resultados (ex: antes e depois de uma mudança de prompt)
    e retorna um relatório de delta.
    """
    delta = current.composite - baseline.composite
    direction = "📈" if delta >= 0 else "📉"
    lines = [
        "",
        "  ── A/B Comparison ──────────────────────────────────────",
        f"  Baseline : {baseline.composite:.3f}  ({baseline.suite})",
        f"  Current  : {current.composite:.3f}  ({current.suite})",
        f"  Delta    : {direction} {delta:+.3f}",
        "",
    ]
    # Métricas que regrediram
    baseline_map = {e.name: e.score for e in baseline.entries}
    regressions = [
        e for e in current.entries
        if e.name in baseline_map and e.score < baseline_map[e.name] - 0.05
    ]
    if regressions:
        lines.append("  ⚠️  Regressions detected:")
        for r in regressions:
            old = baseline_map[r.name]
            lines.append(f"     {r.name}: {old:.3f} → {r.score:.3f} ({r.score - old:+.3f})")
    else:
        lines.append("  ✅ No significant regressions.")
    lines.append("")
    return "\n".join(lines)
