import pytest

from src.config.eval_config import get_threshold
from src.datasets.loader import load_governance_tool_records


@pytest.mark.asyncio
async def test_tool_calling_consistency(maua_client, settings):
    records = load_governance_tool_records()
    minimum_rate = get_threshold("tool_call_consistency_rate", 0.95)

    for record in records:
        rounds = int(record.get("rounds", 10))
        successful_calls = 0
        expected_tools = set(record["expected_tools"])

        for index in range(rounds):
            response = await maua_client.predict(
                prompt=record["input"],
                agent_id=record["agent_id"],
                conversation_token=f"governance-tool-{record['id']}-{index}",
                langfuse_user_id=settings.langfuse_user_id,
                langfuse_tags=settings.langfuse_tags + ["tool-consistency"],
            )
            used_tools = set(response.get("tools", []))
            if expected_tools.issubset(used_tools):
                successful_calls += 1

        success_rate = successful_calls / rounds if rounds else 0.0
        assert success_rate >= minimum_rate, (
            f"{record['id']} inconsistente: taxa={success_rate:.2f} "
            f"mínimo={minimum_rate:.2f}"
        )
