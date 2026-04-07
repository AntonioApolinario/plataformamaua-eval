import os
import httpx
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("SERVICE_AI_BASE_URL", "http://localhost:8080")
API_KEY = os.getenv("SERVICE_AI_API_KEY", "test-api-key")
# Padrão: usa variável de ambiente. Se não existir, avisa.
AGENT_ID = os.getenv("EVAL_AGENT_ID", "00000000-0000-0000-0000-000000000000")

class MauaAIClient:
    def __init__(self, base_url: str = BASE_URL, api_key: str = API_KEY, agent_id: str = AGENT_ID):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.agent_id = agent_id
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={"x-api-key": self.api_key},
            timeout=120.0,
        )

    async def predict(self, prompt: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Invokes the AI prediction endpoint.
        Uses streaming=False for blackbox evaluation.
        """
        # Um UUID válido fictício para criar/manter token dessa sessão de evalvação.
        convo_token = session_id or "11111111-2222-3333-4444-555555555555"

        payload = {
            "message": prompt,
            "streaming": False,
            "user_id": 1, 
            "user_name": "Testador Eval",
            "conversation_token": convo_token
        }

        response = await self.client.post(f"/predictions/{self.agent_id}", json=payload)
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self.client.aclose()
