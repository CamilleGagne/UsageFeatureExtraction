from src.dynexec.Orchestrator import Orchestrator


def test_sanity():
    orch = Orchestrator("dep1.json", {"lang": "fr"})

    orch.run_all(["test test."])

    assert orch.deps
