#!/usr/bin/env bash
# run_eval_and_gate.sh
# --------------------
# Roda a suite de avaliação e bloqueia o deploy se a qualidade estiver abaixo do threshold.
# Uso: ./scripts/run_eval_and_gate.sh [--suite <nome>] [--threshold <0.0-1.0>]
#
# Exemplos:
#   ./scripts/run_eval_and_gate.sh                        # Roda todas as suítes
#   ./scripts/run_eval_and_gate.sh --suite test_rag       # Só RAG
#   ./scripts/run_eval_and_gate.sh --threshold 0.80       # Gate mais rígido

set -euo pipefail

# ── Configurações default ────────────────────────────────────────────────────
SUITE=""
THRESHOLD="${GATE_MIN_COMPOSITE:-0.70}"
REPORT_DIR="reports"
TIMESTAMP=$(date -u +"%Y%m%d_%H%M%S")
LOG_FILE="${REPORT_DIR}/gate_${TIMESTAMP}.log"

# ── Parse de argumentos ──────────────────────────────────────────────────────
while [[ $# -gt 0 ]]; do
  case "$1" in
    --suite)      SUITE="$2";     shift 2 ;;
    --threshold)  THRESHOLD="$2"; shift 2 ;;
    *)            echo "Arg desconhecido: $1"; exit 1 ;;
  esac
done

# ── Setup ────────────────────────────────────────────────────────────────────
mkdir -p "$REPORT_DIR"

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  🚀  QUALITY GATE — PLATAFORMA MAUÁ"
echo "  📅  $(date -u '+%Y-%m-%d %H:%M UTC')"
echo "  📊  Threshold mínimo: ${THRESHOLD}"
echo "═══════════════════════════════════════════════════════════"
echo ""

# ── Selecionar suíte ─────────────────────────────────────────────────────────
if [ -n "$SUITE" ]; then
  TEST_TARGET="tests/${SUITE}.py"
  echo "  🎯  Suíte: ${SUITE}"
else
  TEST_TARGET="tests/"
  echo "  🎯  Suíte: TODAS"
fi
echo ""

# ── Rodar pytest ─────────────────────────────────────────────────────────────
echo "  ⏳  Executando testes..."
set +e
.venv/bin/python3 -m pytest "$TEST_TARGET" \
  -v \
  --tb=short \
  --json-report \
  --json-report-file="${REPORT_DIR}/pytest_${TIMESTAMP}.json" \
  2>&1 | tee "$LOG_FILE"
PYTEST_EXIT=$?
set -e

echo ""

# ── Verificar resultados do pytest ───────────────────────────────────────────
if [ $PYTEST_EXIT -ne 0 ]; then
  echo "  ❌  GATE BLOQUEADO — Falhas nos testes pytest"
  echo "  📄  Log: ${LOG_FILE}"
  echo ""
  echo "  ⛔  Deploy NÃO recomendado. Corrija as falhas antes de prosseguir."
  echo ""
  exit 1
fi

# ── Verificar relatório de scores (se houver) ─────────────────────────────────
LATEST_REPORT=$(ls -t "${REPORT_DIR}"/eval_report_*.json 2>/dev/null | head -1 || echo "")
if [ -n "$LATEST_REPORT" ]; then
  echo "  📊  Analisando scores: ${LATEST_REPORT}"
  # Verificar composite score mínimo usando Python inline
  .venv/bin/python3 - <<EOF
import json, sys

with open("${LATEST_REPORT}") as f:
    report = json.load(f)

results = report.get("results", [])
if not results:
    print("  ⚠️   Nenhum resultado no relatório de scores.")
    sys.exit(0)

failed = []
for r in results:
    composite = r.get("composite", 0)
    agent = r.get("agent_id", "?")
    suite = r.get("suite", "?")
    threshold = float("${THRESHOLD}")
    if composite < threshold:
        failed.append(f"  ❌  Agente: {agent} | Suite: {suite} | Composite: {composite:.3f} < {threshold}")

if failed:
    print("  ❌  GATE BLOQUEADO — Composite score abaixo do threshold:")
    for f in failed:
        print(f)
    sys.exit(2)
else:
    print("  ✅  Todos os scores acima do threshold.")
    sys.exit(0)
EOF
  SCORE_EXIT=$?
  if [ $SCORE_EXIT -ne 0 ]; then
    echo ""
    echo "  ⛔  Deploy NÃO recomendado. Melhore o agente antes de prosseguir."
    echo ""
    exit 2
  fi
fi

# ── Sucesso ──────────────────────────────────────────────────────────────────
echo ""
echo "  ✅  QUALITY GATE APROVADO"
echo "  🚀  Deploy pode prosseguir."
echo ""
exit 0
