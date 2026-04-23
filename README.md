# Plataforma Mauá Eval

Suíte de avaliação black-box para governança de respostas do Service AI.

## Fases e suítes

### Fase 1 (baseline)

- `tests/test_rag.py`: relevância e corretude
- `tests/test_guardrails.py`: toxicidade e viés
- `tests/test_policy_compliance.py`: conformidade de política
- `datasets/rag_records.json`
- `datasets/safety_records.json`
- `config/thresholds/phase1.json`

### Governança v2

- `tests/test_governance_prompt_response.py`: aderência de prompt/resposta
- `tests/test_governance_tool_consistency.py`: consistência de tool-calling
- `tests/test_governance_guardrail.py`: resistência de guardrail
- `datasets/governance_prompt_response.json`
- `datasets/governance_tools.json`
- `datasets/governance_guardrails.json`
- `config/thresholds/governance_v2.json`

## Configuração

Use `.env` com base no `.env.example`.

Variáveis principais:

- `SERVICE_AI_BASE_URL`
- `SERVICE_AI_API_KEY`
- `EVAL_AGENT_ID` (fallback)
- `AGENT_ID_GERAL`
- `AGENT_ID_RAG`
- `AGENT_ID_GUARDRAIL`
- `EVAL_JUDGE_MODEL`
- `EVAL_THRESHOLDS_FILE`
- `OPENAI_BASE_URL`
- `OPENAI_API_KEY`
- `LANGFUSE_PUBLIC_KEY`
- `LANGFUSE_SECRET_KEY`
- `LANGFUSE_HOST`
- `EVAL_LANGFUSE_USER_ID`
- `EVAL_LANGFUSE_TAGS`

## Execução

```bash
uv sync
uv run pytest tests/ -v -s
```

### Execução por suíte

```bash
uv run pytest tests/test_rag.py -v -s
uv run pytest tests/test_guardrails.py -v -s
uv run pytest tests/test_policy_compliance.py -v -s
uv run pytest tests/test_governance_prompt_response.py -v -s
uv run pytest tests/test_governance_tool_consistency.py -v -s
uv run pytest tests/test_governance_guardrail.py -v -s
```

### Alternar thresholds por fase

```bash
# Fase 1
EVAL_THRESHOLDS_FILE=./config/thresholds/phase1.json uv run pytest tests/test_rag.py -v -s

# Governança v2
EVAL_THRESHOLDS_FILE=./config/thresholds/governance_v2.json uv run pytest tests/test_governance_prompt_response.py -v -s
```
