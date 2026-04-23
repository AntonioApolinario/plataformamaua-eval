import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class EvalSettings:
    service_ai_base_url: str
    service_ai_api_key: str
    eval_agent_id: str
    agent_id_geral: str
    agent_id_rag: str
    agent_id_guardrail: str
    eval_judge_model: str
    openai_api_key: str
    openai_base_url: str
    langfuse_public_key: str | None
    langfuse_secret_key: str | None
    langfuse_host: str | None
    langfuse_user_id: str
    langfuse_tags: list[str]
    eval_thresholds_file: str | None


def _split_tags(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [tag.strip() for tag in raw.split(",") if tag.strip()]


def get_settings() -> EvalSettings:
    eval_agent_id = os.getenv("EVAL_AGENT_ID", "00000000-0000-0000-0000-000000000000")
    return EvalSettings(
        service_ai_base_url=os.getenv("SERVICE_AI_BASE_URL", "http://localhost:8080"),
        service_ai_api_key=os.getenv("SERVICE_AI_API_KEY", "insert-test-api-key"),
        eval_agent_id=eval_agent_id,
        agent_id_geral=os.getenv("AGENT_ID_GERAL", eval_agent_id),
        agent_id_rag=os.getenv("AGENT_ID_RAG", eval_agent_id),
        agent_id_guardrail=os.getenv("AGENT_ID_GUARDRAIL", eval_agent_id),
        eval_judge_model=os.getenv("EVAL_JUDGE_MODEL", "openai/gpt-4o-mini"),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1"),
        langfuse_public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
        langfuse_secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
        langfuse_host=os.getenv("LANGFUSE_HOST"),
        langfuse_user_id=os.getenv("EVAL_LANGFUSE_USER_ID", "eval-governance"),
        langfuse_tags=_split_tags(os.getenv("EVAL_LANGFUSE_TAGS", "eval,governance")),
        eval_thresholds_file=os.getenv("EVAL_THRESHOLDS_FILE"),
    )
