import os

from usagefeatureextraction.dynexec.Orchestrator import Orchestrator, Unit, UnitType
import usagefeatureextraction as ufe
from unittest.mock import patch, mock_open
import json

current_dir = os.path.dirname(__file__)
dependencies_path = os.path.join(current_dir, 'dependencies.json')

TEST_DATA_PATH = os.path.join(os.path.dirname(current_dir), "test_data/")
ORCH_EN = Orchestrator(dependencies_path, {"lang": "en"})


def test_sanity_cha():
    path = TEST_DATA_PATH + "simple_001-0.cha"
    data = ORCH_EN.run_all([path])

    assert isinstance(data, dict)
    assert all(isinstance(k, str) for k, v in data.items())
    assert all(isinstance(v, dict) for k, v in data.items())
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 39


def test_sanity_cha_no_corrections():
    path = TEST_DATA_PATH + "simple_001-0.cha"
    orch = Orchestrator(dependencies_path, {"lang": "en", "postagging_corrections": False})
    data = orch.run_all([path])

    assert isinstance(data, dict)
    assert all(isinstance(k, str) for k, v in data.items())
    assert all(isinstance(v, dict) for k, v in data.items())
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 39


def test_orchestrator_run_measures():
    path = TEST_DATA_PATH + "simple_001-0.cha"
    data = ORCH_EN.run_measure([path], ["disfluencies", "errors", "pos_distribution"])

    assert isinstance(data, dict)
    assert len(data) == 1
    assert all(isinstance(k, str) for k, v in data.items())
    assert all(isinstance(v, dict) for k, v in data.items())
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 13


def test_orchestrator_run_measures_no_corrections():
    path = TEST_DATA_PATH + "simple_001-0.cha"
    orch = Orchestrator(dependencies_path, {"lang": "en", "postagging_corrections": False})
    data = orch.run_measure([path], ["disfluencies", "errors"])

    assert len(data) == 1
    assert all(isinstance(k, str) for k, v in data.items())
    assert all(isinstance(v, dict) for k, v in data.items())
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 9


def test_extract_tasks():
    tasks_list = ORCH_EN._extract_tasks(["cha", "lexicon", "pos_distribution"])

    assert tasks_list is not None
    assert isinstance(tasks_list, list)
    assert all(isinstance(item, list) for item in tasks_list)
    assert len(tasks_list) == 3
    assert len(tasks_list[0]) == 1
    assert len(tasks_list[1]) == 2
    assert len(tasks_list[2]) == 2


def test_find_reader_cha():
    path = TEST_DATA_PATH + "simple_001-0.cha"
    reader = ORCH_EN._find_reader(path)

    assert isinstance(reader, ufe.dynexec.Orchestrator.Unit)
    assert reader.utype.name == 'READER'
    assert reader.name == 'cha'


def test_find_reader_from_pipeline_cha():
    reader = ORCH_EN._find_reader(['cha', 'pos_tagging'])

    assert isinstance(reader, ufe.dynexec.Orchestrator.Unit)
    assert reader.utype.name == 'READER'
    assert reader.name == 'cha'


def test_find_reader_text():
    path = TEST_DATA_PATH + "simple_text.txt"
    reader = ORCH_EN._find_reader(path)

    assert isinstance(reader, ufe.dynexec.Orchestrator.Unit)
    assert reader.utype.name == 'READER'
    assert reader.name == 'text'


def test_find_reader_from_pipeline_text():
    reader = ORCH_EN._find_reader(['txt', 'lexicon', 'errors'])

    assert isinstance(reader, ufe.dynexec.Orchestrator.Unit)
    assert reader.utype.name == 'READER'
    assert reader.name == 'text'


"""
============ TESTS DEPENDENCIES AND PARAMETERS ============
On mock le fichier de dépendance ainsi qu l'unité qui sera passée à la fonction qu'on test afin d'éviter qu'un
changement au fichier de dépendance ne soit la cause d'un test qui ne fonctionnerait pas.
"""
mock_dependencies = {
    "pipelines": [
        []
    ],
    "transformations": [
        {
            "name": "transformation1",
            "description": "description1",
            "dependencies": [],
            "call": "",
            "parameters": []
        },
        {
            "name": "transformation2",
            "description": "description2",
            "dependencies": ["transformation1"],
            "call": "",
            "parameters": []
        }
    ],
    "measures": [
        {
            "name": "measure1",
            "description": "Description3",
            "dependencies": ["transformation2::param_one:True"],
            "call": ""
        },
        {
            "name": "measure2",
            "description": "Description4",
            "dependencies": [],
            "call": ""
        },
    ],
    "sources": [
        {
            "name": "cha",
            "description": "CHAT formatted transcription file",
            "extension": ".cha|.chat",
            "call": ""
        },
    ],
}
unit = Unit({
    "name": "measure1",
    "description": "Description3",
    "dependencies": ["transformation2::param_one:True"],
    "call": "",
    "parameters": []
}, UnitType.MEASURE)


def test_get_dependencies_and_update_config_no_params():
    mock_raw_json = json.dumps(mock_dependencies)
    mock_depend_file = "mock_dependencies.json"
    mock_config = {"lang": "fr"}

    with patch("os.path.exists", return_value=True), \
            patch("builtins.open", mock_open(read_data=mock_raw_json)), \
            patch("json.load", return_value=mock_dependencies):
        # DÉBUT DU TEST
        orch = Orchestrator(mock_depend_file, mock_config)
        dependencies = orch._get_dependencies_and_update_config(unit)

        # Validate the behavior
        assert dependencies is not None
        assert mock_config is not None
        assert mock_config['param_one'] is True
        assert len(mock_config) == 2
        assert isinstance(dependencies, list)
        assert dependencies[0].name == "transformation1"
        assert dependencies[1].name == "transformation2"
        assert dependencies[2].name == "measure1"
        assert all(isinstance(item, Unit) for item in dependencies)


def test_get_dependencies_and_update_config_with_params():
    mock_raw_json = json.dumps(mock_dependencies)
    mock_depend_file = "mock_dependencies.json"
    mock_config = {"lang": "fr", "param_one":False}

    with patch("os.path.exists", return_value=True), \
            patch("builtins.open", mock_open(read_data=mock_raw_json)), \
            patch("json.load", return_value=mock_dependencies):
        # DÉBUT DU TEST
        orch = Orchestrator(mock_depend_file, mock_config)
        dependencies = orch._get_dependencies_and_update_config(unit)

        # Validate the behavior
        assert dependencies is not None
        assert mock_config is not None
        assert mock_config['param_one'] is False
        assert len(mock_config) == 2
        assert isinstance(dependencies, list)
        assert dependencies[0].name == "transformation1"
        assert dependencies[1].name == "transformation2"
        assert dependencies[2].name == "measure1"
        assert all(isinstance(item, Unit) for item in dependencies)
