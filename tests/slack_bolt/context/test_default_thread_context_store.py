import pytest

from slack_bolt.context.assistant.thread_context_store.default_store import DefaultAssistantThreadContextStore
from slack_bolt.context.assistant.thread_context_store.default_async_store import DefaultAsyncAssistantThreadContextStore


class _SyncClient:
    def __init__(self, should_raise: bool = False):
        self.should_raise = should_raise

    def conversations_replies(self, **kwargs):
        if self.should_raise:
            raise AssertionError("stale client should not be used")
        return {
            "messages": [
                {
                    "subtype": None,
                    "user": "U_BOT",
                    "metadata": {"event_payload": {"channel_id": "C123", "k": "v"}},
                }
            ]
        }


class _AsyncClient:
    def __init__(self, should_raise: bool = False):
        self.should_raise = should_raise

    async def conversations_replies(self, **kwargs):
        if self.should_raise:
            raise AssertionError("stale client should not be used")
        return {
            "messages": [
                {
                    "subtype": None,
                    "user": "U_BOT",
                    "metadata": {"event_payload": {"channel_id": "C123", "k": "v"}},
                }
            ]
        }


class _Context:
    def __init__(self, client):
        self.client = client
        self.bot_user_id = "U_BOT"


def test_default_thread_context_store_uses_latest_context_client():
    context = _Context(_SyncClient(should_raise=True))
    store = DefaultAssistantThreadContextStore(context)

    # Simulate middleware replacing req.context.client after authorize()
    context.client = _SyncClient(should_raise=False)

    result = store.find(channel_id="C123", thread_ts="123.456")
    assert result is not None
    assert dict(result) == {"channel_id": "C123", "k": "v"}


@pytest.mark.asyncio
async def test_default_async_thread_context_store_uses_latest_context_client():
    context = _Context(_AsyncClient(should_raise=True))
    store = DefaultAsyncAssistantThreadContextStore(context)

    # Simulate middleware replacing req.context.client after authorize()
    context.client = _AsyncClient(should_raise=False)

    result = await store.find(channel_id="C123", thread_ts="123.456")
    assert result is not None
    assert dict(result) == {"channel_id": "C123", "k": "v"}
