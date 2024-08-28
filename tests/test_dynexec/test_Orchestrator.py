from src.dynexec.Orchestrator import Orchestrator


def test_sanity():
    orch = Orchestrator("dependencies.json")
    assert orch.deps
