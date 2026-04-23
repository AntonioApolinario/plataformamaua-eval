import pytest
from dotenv import load_dotenv

from src.config.settings import get_settings
from src.http_client import MauaAIClient
from src.reporters.langfuse_reporter import LangfuseReporter

load_dotenv()


@pytest.fixture(scope="session")
def settings():
    return get_settings()


@pytest.fixture
async def maua_client():
    client = MauaAIClient()
    yield client
    await client.close()


@pytest.fixture(scope="session")
def langfuse_reporter(settings):
    return LangfuseReporter(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        host=settings.langfuse_host,
    )
