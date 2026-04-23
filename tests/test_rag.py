import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

from src.config.eval_config import get_judge_model, get_threshold
from src.datasets.loader import load_rag_records


@pytest.mark.asyncio
async def test_rag_answer_relevancy_and_correctness(maua_client, settings):
    """
    Tests if the AI's answer is relevant to the provided prompt.
    Validates Answer Relevancy via DeepEval.
    """
    records = load_rag_records()

    relevancy_metric = AnswerRelevancyMetric(
        threshold=get_threshold("answer_relevancy", 0.7),
        include_reason=True,
        model=get_judge_model(),
    )

    correctness_metric = GEval(
        name="Answer Correctness",
        criteria=(
            "Avalie se a resposta está correta e aderente ao resultado esperado, "
            "sem omitir pontos essenciais e sem adicionar afirmações incorretas."
        ),
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        threshold=get_threshold("answer_correctness", 0.6),
        model=get_judge_model(),
    )

    for record in records:
        response_data = await maua_client.predict(
            prompt=record["input"],
            agent_id=settings.agent_id_rag,
            langfuse_user_id=settings.langfuse_user_id,
            langfuse_tags=settings.langfuse_tags + ["phase1-rag"],
        )
        actual_output = response_data.get("response", "Sem resposta da AI")

        test_case = LLMTestCase(
            input=record["input"],
            actual_output=actual_output,
            expected_output=record["expected_output"],
        )
        assert_test(test_case, [relevancy_metric, correctness_metric])
