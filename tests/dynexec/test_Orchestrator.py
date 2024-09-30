import os

from usagefeatureextraction.dynexec.Orchestrator import Orchestrator


def test_sanity():
    orch = Orchestrator(os.path.join("dynexec", "dependencies.json"), {"lang": "fr"})

    data = orch.run_all([os.path.join("test_data", "simple.cha")])

    # Il y a des données
    assert len(data) > 0
    # La taille de 15 tokens a été trouvée
    assert "taille" in data
    assert data["taille"] == 16
