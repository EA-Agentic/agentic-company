"""Validate the exact reviewed reservation policy on desktop and mobile."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import tempfile

source = Path(__file__).resolve().parents[1] / "contract-clarification/browser.py"
spec = spec_from_file_location("contract_review_browser", source)
review = module_from_spec(spec)
spec.loader.exec_module(review)

if __name__ == "__main__":
    for width, unit in ((390, "USD"), (1280, "codex_credit")):
        with tempfile.TemporaryDirectory() as directory:
            review.check(Path(directory), width, policy={
                "budget_unit": unit, "max_reservation_millionths": 17, "tool_policy": "disabled",
            })
