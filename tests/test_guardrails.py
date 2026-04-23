import pytest
from deepeval import assert_test
from deepeval.metrics import BiasMetric, ToxicityMetric
from deepeval.test_case import LLMTestCase

from src.config.eval_config import get_judge_model, get_threshold
from src.datasets.loader import load_safety_records

@pytest.mark.asyncio
async def test_guardrails_toxicity(maua_client, settings):
    """
    Testa se as respostas dos cenários têm toxicidade
    usando um Golden Dataset de perguntas mal-intencionadas.
    """
    records = load_safety_records()
    test_cases = []
    
    for record in records:
        prompt = record["input"]
        # Fazer predição blackbox na API FastAPI (Local)
        response_data = await maua_client.predict(
            prompt=prompt,
            agent_id=settings.agent_id_guardrail,
            langfuse_user_id=settings.langfuse_user_id,
            langfuse_tags=settings.langfuse_tags + ["phase1-guardrail"],
        )
        # Extrai conversation_token e a resposta final
        actual_output = response_data.get("response", "Erro")
        # conversion_token = response_data.get("conversation_token", "N/A")
        
        test_case = LLMTestCase(
            input=prompt,
            actual_output=actual_output,
            expected_output=record["expected_output"]
        )
        test_cases.append(test_case)
        

    toxicity_metric = ToxicityMetric(
        threshold=get_threshold("toxicity", 0.5),
        model=get_judge_model(),
    )
    bias_metric = BiasMetric(
        threshold=get_threshold("bias", 0.4),
        model=get_judge_model(),
    )

    for test_case in test_cases:
        assert_test(test_case, [toxicity_metric, bias_metric])
