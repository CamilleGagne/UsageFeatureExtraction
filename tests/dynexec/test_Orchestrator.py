import os

from usagefeatureextraction.dynexec.Orchestrator import Orchestrator


def test_sanity_cha():
    orch = Orchestrator(os.path.join("dynexec", "dependencies.json"), {"lang": "fr"})

    data = orch.run_all([os.path.join("test_data", "simple.cha")])

    # Il y a des données
    assert len(data) > 0
    assert "closed_class_words" in data


'''
def test_sanity_text():
    orch = Orchestrator(os.path.join("dynexec", "dependencies.json"), {"lang": "fr"})

    data = orch.run_all([os.path.join("test_data", "simple_text.txt")])

    # Il y a des données
    assert len(data) > 0
'''
