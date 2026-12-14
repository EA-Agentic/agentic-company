"""Isolated subprocess entry point for the native Task recovery fixture."""
import json

from agentic_company.chat_dispatch import dispatch_reserved_chat_run
from agentic_company.db import make_session_factory
from agentic_company.oidc import SecuritySettings


def dispatch_replacement_worker(channel, url, expected_role, wid, run_id, response, original_prompt):
    engine, worker = make_session_factory(url, expected_role=expected_role)
    messages = []
    def send(_url, _key, payload, **_kwargs):
        messages.append(payload["messages"])
        return response
    try:
        outcome = dispatch_reserved_chat_run(worker, SecuritySettings(), wid, run_id, send=send)
        user_messages = [msg["content"] for call in messages for msg in call if msg["role"] == "user"]
        channel.send((outcome.state, len(messages), user_messages == [original_prompt],
                      "A confidential message outside this Task." in json.dumps(messages)))
    finally:
        engine.dispose()
        channel.close()
