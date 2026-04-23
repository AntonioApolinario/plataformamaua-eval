from typing import Any, Dict, Optional

import httpx

from src.config.settings import get_settings


class MauaAIClient:
    def __init__(self):
        settings = get_settings()
        self.base_url = settings.service_ai_base_url.rstrip("/")
        self.api_key = settings.service_ai_api_key
        self.default_agent_id = settings.eval_agent_id
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={"x-api-key": self.api_key},
            timeout=120.0,
        )

    async def predict(
        self,
        *,
        prompt: str,
        agent_id: Optional[str] = None,
        conversation_token: Optional[str] = None,
        session_id: Optional[str] = None,
        langfuse_user_id: Optional[str] = None,
        langfuse_tags: Optional[list[str]] = None,
        user_id: int = 1,
        user_name: str = "Governance Eval",
    ) -> Dict[str, Any]:
        """
        Invokes the AI prediction endpoint.
        Uses streaming=False for blackbox evaluation.
        """
        # Compatibilidade: session_id antigo tem precedência apenas quando conversation_token não é enviado.
        convo_token = (
            conversation_token
            or session_id
            or "11111111-2222-3333-4444-555555555555"
        )
        target_agent_id = agent_id or self.default_agent_id

        headers: Dict[str, str] = {}
        if langfuse_user_id:
            headers["X-Langfuse-User-Id"] = langfuse_user_id
        if langfuse_tags:
            headers["X-Langfuse-Tags"] = ",".join(langfuse_tags)

        payload = {
            "message": prompt,
            "streaming": False,
            "user_id": user_id,
            "user_name": user_name,
            "conversation_token": convo_token,
        }

        response = await self.client.post(
            f"/predictions/{target_agent_id}",
            json=payload,
            headers=headers,
        )
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self.client.aclose()
