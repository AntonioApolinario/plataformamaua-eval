import pytest
import os
from dotenv import load_dotenv
from deepeval.test_case import LLMTestCase
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric
from deepeval import assert_test
from src.http_client import MauaAIClient

load_dotenv()

@pytest.fixture
async def maua_client():
    client = MauaAIClient()
    yield client
    await client.close()


@pytest.mark.asyncio
async def test_rag_answer_relevancy(maua_client: MauaAIClient):
    """
    Tests if the AI's answer is relevant to the provided prompt.
    Validates Answer Relevancy via DeepEval.
    """
    prompt = "Quais são os principais objetivos da Plataforma Mauá V2?"
    
    # Simula a predição na API do Service AI local
    response_data = await maua_client.predict(prompt=prompt)
    actual_output = response_data.get("response", "Sem resposta da AI")
    # In a real case, adjust the field above based on the actual JSON structure returned by the AI

    # Definir métricas de relevância usando litellm como proxy
    relevancy_metric = AnswerRelevancyMetric(
        threshold=0.7, 
        include_reason=True, 
        model="GPT 5 Chat", # O LiteLLM receberá essa call e encaminhará pra onde você quiser
    )
    
    # Criar TestCase para o DeepEval
    test_case = LLMTestCase(
        input=prompt,
        actual_output=actual_output,
        # retrieved_context=["A Plataforma Mauá V2 visa modernizar e integrar..."]  # Replace if context is available
    )
    
    # Executa a assertiva da métrica e (se configurado) já envia automaticamente pro Langfuse via ambiente
    assert_test(test_case, [relevancy_metric])
