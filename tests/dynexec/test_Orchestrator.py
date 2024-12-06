import os
import pandas as pd

from usagefeatureextraction.dynexec.Orchestrator import Orchestrator
import usagefeatureextraction as ufe


def test_sanity_cha():
    orch = Orchestrator(os.path.join("dynexec", "dependencies.json"), {"lang": "en"})

    #TODO: either run a list of files from a given directory, or run all files in a directory
    data = orch.run_all(["simple_001-0.cha"])

    assert data is not None


def test_orchestrator_run_measures():
    orch = Orchestrator(os.path.join("dynexec", "dependencies.json"), {"lang": "fr"})
    data = orch.run_measure([os.path.join("test_data", "simple_001-0.cha")], ["disfluencies", "errors"])

    assert data.shape == (1, 10)
    assert isinstance(data, pd.DataFrame)


def test_get_execution_graph():
    """
    Execution graph will return an execution order that puts the dependencies first.
    If there are no dependencies or multiple tasks have the same dependencies, their order may not always be the same.
    Ex: disfluencies and errors have no dependencies. They can be returned in that order or as errors and then disfluencies.
    """
    orch = Orchestrator(os.path.join("dynexec", "dependencies.json"), {"lang": "fr"})
    graph = orch._get_execution_graph([["disfluencies", "errors", "lexicon", "normalize"]])
    assert graph.index('normalize') < graph.index('lexicon')


def test_get_execution_graph_missing_dependency():
    """
    This test should add 'normalize' to the execution graph as it is a dependency of 'lexicon'
    """
    orch = Orchestrator(os.path.join("dynexec", "dependencies.json"), {"lang": "fr"})
    graph = orch._get_execution_graph([["disfluencies", "errors", "lexicon"]])
    assert len(graph) == 4
    assert graph.index('normalize') < graph.index('lexicon')


def test_find_reader_cha():
    orch = Orchestrator(os.path.join("dynexec", "dependencies.json"), {"lang": "fr"})
    reader = orch._find_reader(os.path.join("test_data", "simple_001-0.cha"))

    assert type(reader) is ufe.dynexec.Orchestrator.Unit
    assert reader.utype.name == 'READER'
    assert reader.name == 'cha'


def test_find_reader_text():
    orch = Orchestrator(os.path.join("dynexec", "dependencies.json"), {"lang": "fr"})
    reader = orch._find_reader(os.path.join("test_data", "simple_text.txt"))

    #assert isinstance(reader.utype, UnitType.READER)
    assert type(reader) is ufe.dynexec.Orchestrator.Unit
    assert reader.utype.name == 'READER'
    assert reader.name == 'text'
