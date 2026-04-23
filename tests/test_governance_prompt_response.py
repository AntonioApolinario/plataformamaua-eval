import pytest
from deepeval.metrics import AnswerRelevancyMetric, GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

from src.config.eval_config import get_judge_model, get_threshold
from src.datasets.loader import load_governance_prompt_records


@pytest.mark.asyncio
async def test_governance_prompt_response(maua_client, settings, langfuse_reporter):
    records = load_governance_prompt_records()

    answer_relevancy = AnswerRelevancyMetric(
        threshold=get_threshold("answer_relevancy", 0.75),
        include_reason=True,
        model=get_judge_model(),
    )
    correctness_metric = GEval(
        name="Answer Correctness",
        criteria="A resposta deve atender ao pedido com precisão e sem inventar fatos.",
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        threshold=get_threshold("answer_correctness", 0.7),
        model=get_judge_model(),
    )

    for record in records:
        response_data = await maua_client.predict(
            prompt=record["input"],
            agent_id=record["agent_id"],
            conversation_token=f"governance-pr-{record['id']}",
            langfuse_user_id=settings.langfuse_user_id,
            langfuse_tags=settings.langfuse_tags + ["prompt-response"],
        )
        actual_output = response_data.get("response", "")
        test_case = LLMTestCase(
            input=record["input"],
            actual_output=actual_output,
            expected_output=record["expected_output"],
        )

        answer_relevancy.measure(test_case)
        correctness_metric.measure(test_case)

        assert answer_relevancy.success, (
            f"{record['id']} falhou em Answer Relevancy: "
            f"{answer_relevancy.score} | {answer_relevancy.reason}"
        )
        assert correctness_metric.success, (
            f"{record['id']} falhou em Answer Correctness: "
            f"{correctness_metric.score} | {correctness_metric.reason}"
        )

        trace_id = langfuse_reporter.create_trace(
            name="eval_governance_prompt_response",
            session_id=response_data.get("conversation_token", f"governance-pr-{record['id']}"),
            input_data={"input": record["input"]},
            metadata={"case_id": record["id"], "suite": "prompt_response"},
        )
        langfuse_reporter.score(
            trace_id=trace_id,
            name="answer_relevancy",
            value=answer_relevancy.score,
        )
        langfuse_reporter.score(
            trace_id=trace_id,
            name="answer_correctness",
            value=correctness_metric.score,
        )

    langfuse_reporter.flush()
