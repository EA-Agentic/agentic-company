"""Check the bounded dependency contract for nested document projections."""
from uuid import NAMESPACE_URL, uuid5

import pytest
from sqlalchemy.orm import Session

from agentic_company.native_decisions import NativeDecisionError, OutputReference, resolve_output_references


def test_nested_document_boundaries(monkeypatch):
    from agentic_company import work_outputs

    with Session() as session:
        graph = {}
        digest = "a" * 64

        def reference(label):
            return OutputReference("document:" + str(uuid5(NAMESPACE_URL, label)), digest)

        def resolve(labels):
            return resolve_output_references(session, "workspace", "reader", "thread",
                                             tuple(reference(label) for label in labels))

        def projection(current, scope, keys):
            assert current is session
            key, = keys
            if key in graph:
                resolve(graph[key])
            return [{"output_ref": key, "content_sha256": digest, "availability": "available",
                     "verification": "recorded_native_task_text"}]

        monkeypatch.setattr(work_outputs, "collect_referenced_outputs", projection)
        for label in ("one", "two"):
            graph[reference(label).output_ref] = ["shared"]
        assert len(resolve(["one", "two"])) == 2

        graph.clear()
        for level in range(7):
            graph[reference(str(level)).output_ref] = [str(level + 1)]
        assert len(resolve(["0"])) == 1
        graph[reference("7").output_ref] = ["8"]
        with pytest.raises(NativeDecisionError, match="NATIVE_OUTPUT_UNAVAILABLE"):
            resolve(["0"])
        graph[reference("0").output_ref] = ["0"]
        with pytest.raises(NativeDecisionError, match="NATIVE_OUTPUT_UNAVAILABLE"):
            resolve(["0"])

        # Eight siblings with seven leaves each consume 64 visits.
        roots = [f"root-{index}" for index in range(8)]
        graph.clear()
        for root in roots:
            graph[reference(root).output_ref] = [f"{root}-{leaf}" for leaf in range(7)]
        assert len(resolve(roots)) == 8
        graph[reference(roots[0]).output_ref].append("extra")
        with pytest.raises(NativeDecisionError, match="NATIVE_OUTPUT_UNAVAILABLE"):
            resolve(roots)
        assert resolve(["unrelated"])[0]["output_ref"] == reference("unrelated").output_ref
