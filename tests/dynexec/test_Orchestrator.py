import os

from usagefeatureextraction.dynexec.Orchestrator import Orchestrator, Unit, UnitType
import usagefeatureextraction as ufe
from unittest.mock import patch, MagicMock
import json

current_dir = os.path.dirname(__file__)
TEST_DATA_PATH = os.path.join(os.path.dirname(current_dir), "test_data/")
ORCH_EN = Orchestrator({"lang": "en"})


def test_sanity_cha_file_list():
    path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
    data = ORCH_EN.run_all([path])

    assert isinstance(data, dict)
    assert all(isinstance(k, str) for k, v in data.items())
    assert all(isinstance(v, dict) for k, v in data.items())
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 39

def test_cha_broken_file():
    path1 = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
    path2 = TEST_DATA_PATH + "cha_files/broken_001-0.cha"
    data = ORCH_EN.run_all([path1,path2])

    assert isinstance(data, dict)
    assert len(data) == 1
    assert "broken_001-0" not in data
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 39

def test_cha_custom_pipeline_file():
    path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
    dependencies_path = os.path.join(current_dir, 'custom_pipeline.json')
    orch = Orchestrator({"lang": "en"}, dependencies_path)
    data = orch.run_all([path])

    assert isinstance(data, dict)
    assert all(isinstance(k, str) for k, v in data.items())
    assert all(isinstance(v, dict) for k, v in data.items())
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 30

def test_cha_with_directory():
    path = TEST_DATA_PATH + 'cha_files'
    data = ORCH_EN.run_all(path)

    assert isinstance(data, dict)
    assert len(data) == 2
    assert all(isinstance(k, str) for k, v in data.items())
    assert all(isinstance(v, dict) for k, v in data.items())
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 39
    assert data['simple_002-0'] is not None
    assert len(data['simple_002-0']) == 39

def test_cha_no_corrections():
    path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
    ORCH_EN.config = {"lang": "en", "postagging_corrections": False}
    data = ORCH_EN.run_all([path])

    assert isinstance(data, dict)
    assert all(isinstance(k, str) for k, v in data.items())
    assert all(isinstance(v, dict) for k, v in data.items())
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 39


def test_orchestrator_run_measures():
    path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
    data = ORCH_EN.run_measures([path], ["disfluencies", "errors", "pos_distribution"])

    assert isinstance(data, dict)
    assert len(data) == 1
    assert all(isinstance(k, str) for k, v in data.items())
    assert all(isinstance(v, dict) for k, v in data.items())
    assert data['simple_001-0'] is not None
    assert len(data['simple_001-0']) == 13


def test_orchestrator_run_measures_no_corrections():
    path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
    ORCH_EN.config = {"lang": "en", "postagging_corrections": False}
    data = ORCH_EN.run_measures([path], ["disfluencies", "errors"])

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
    path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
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
    path = TEST_DATA_PATH + "text_files/simple_text.txt"
    reader = ORCH_EN._find_reader(path)

    assert isinstance(reader, ufe.dynexec.Orchestrator.Unit)
    assert reader.utype.name == 'READER'
    assert reader.name == 'text'


def test_find_reader_from_pipeline_text():
    reader = ORCH_EN._find_reader(['text', 'lexicon', 'errors'])

    assert isinstance(reader, ufe.dynexec.Orchestrator.Unit)
    assert reader.utype.name == 'READER'
    assert reader.name == 'text'


# ============ TESTS DEPENDENCIES AND PARAMETERS ============

unit = Unit({
    "name": "measure1",
    "description": "Description3",
    "dependencies": ["transformation2::param_one:True"],
    "call": "",
    "parameters": []
}, UnitType.MEASURE)
parameters_path = os.path.join(current_dir, 'test_parameters.json')


def test_get_dependencies_and_update_config_no_params():
    with patch("usagefeatureextraction.dynexec.Orchestrator.DEPENDENCY_FILE", parameters_path):
        orch = Orchestrator({"lang": "en"})
        dependencies = orch._get_dependencies_and_update_config(unit)

    assert dependencies is not None
    assert orch.config is not None
    assert orch.config['param_one'] is True
    assert len(orch.config) == 2
    assert isinstance(dependencies, list)
    assert dependencies[0].name == "transformation1"
    assert dependencies[1].name == "transformation2"
    assert dependencies[2].name == "measure1"
    assert all(isinstance(item, Unit) for item in dependencies)


def test_get_dependencies_and_update_config_with_params():
    with patch("usagefeatureextraction.dynexec.Orchestrator.DEPENDENCY_FILE", parameters_path):
        orch = Orchestrator({"lang": "en", "param_one": False})
        dependencies = orch._get_dependencies_and_update_config(unit)

    assert dependencies is not None
    assert orch.config is not None
    assert orch.config['param_one'] is False
    assert len(orch.config) == 2
    assert isinstance(dependencies, list)
    assert dependencies[0].name == "transformation1"
    assert dependencies[1].name == "transformation2"
    assert dependencies[2].name == "measure1"
    assert all(isinstance(item, Unit) for item in dependencies)
