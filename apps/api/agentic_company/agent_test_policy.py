"""Synthetic, private one-shot Agent test policy shared by admission and message creation."""

import hashlib
import json

AGENT_TEST_PROMPT = "This is a synthetic configuration test. In three short sentences, state your role, describe how you handle an ambiguous request, and explain when you ask for human review. Do not request tools or external information."
AGENT_TEST_MAX_OUTPUT_TOKENS = 256


def agent_test_quote(turn_id, context, config_sha256, price_id, capacity_id, skill_pins,
                     output_tokens, currency, amount):
    """Bind one private test to the exact reviewed configuration and cost."""
    fields = ['agent-test-v1', turn_id, context, config_sha256, price_id, capacity_id,
              skill_pins, output_tokens, currency, amount]
    return hashlib.sha256(json.dumps(fields, separators=(',', ':')).encode()).hexdigest()


def run_test_quote(run, turn_id):
    """Rebuild the confirmation from committed values, including on idempotent replay."""
    credits = run.budget_microcredits is not None
    return agent_test_quote(
        turn_id, run.context_sha256, hashlib.sha256(run.config_snapshot_json.encode()).hexdigest(),
        run.price_revision_id, run.capacity_revision_id, run.prompt_skill_pins_json,
        run.output_token_bound, 'codex_credit' if credits else 'USD',
        run.budget_microcredits if credits else run.budget_microusd)
