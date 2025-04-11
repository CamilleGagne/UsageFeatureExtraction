from os import path
import pytest

from usagefeatureextraction.dynexec.Orchestrator import Orchestrator, Unit, UnitType
from usagefeatureextraction.transformations.nlp import NlpProcessing
from unittest.mock import patch

CURRENT_DIR = path.dirname(__file__)
TEST_DATA_PATH = path.join(path.dirname(CURRENT_DIR), "test_data/")
SIMPLE_001_COMPLETE_MEASURES = 63


class TestPipelines:
    orch = Orchestrator({"lang": "en"})

    def test_run_specific_pipeline(self):
        path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
        data = self.orch.run_pipeline([path], ["FullPipeline"])

        assert isinstance(data, dict)
        assert data['simple_001-0'] is not None
        assert all(isinstance(k, str) for k, v in data['simple_001-0'].items())
        assert all(not isinstance(v, dict) for k, v in data['simple_001-0'].items())
        assert len(data['simple_001-0']) == SIMPLE_001_COMPLETE_MEASURES

    def test_run_all_pipelines(self):
        file_path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
        with patch("usagefeatureextraction.dynexec.Orchestrator.DEPENDENCY_FILE",
                   path.join(CURRENT_DIR, 'test_dependencies.json')):
            data = self.orch.run_pipeline([file_path])

        assert isinstance(data, dict)
        assert all(isinstance(k, str) for k, v in data.items())
        assert all(isinstance(v, dict) for k, v in data.items())
        assert data['simple_001-0'] is not None
        assert len(data['simple_001-0']) == SIMPLE_001_COMPLETE_MEASURES

    def test_cha_custom_pipeline_file(self):
        file_path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
        dependencies_path = path.join(CURRENT_DIR, 'custom_pipeline.json')
        orch = Orchestrator({"lang": "en"}, dependencies_path)
        data = orch.run_pipeline([file_path])

        assert isinstance(data, dict)
        assert all(isinstance(k, str) for k, v in data.items())
        assert all(isinstance(v, dict) for k, v in data.items())
        assert data['simple_001-0'] is not None
        assert len(data['simple_001-0']) == 35

    def test_pipeline_with_modification(self):
        file_path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
        self.orch.config = {"lang": "en", "postagging_corrections": False}

        with patch.object(NlpProcessing, '_adjust_pos_tags', wraps=NlpProcessing._adjust_pos_tags) as mock_method:
            data = self.orch.run_pipeline([file_path])
            mock_method.assert_not_called()

        assert isinstance(data, dict)
        assert all(isinstance(k, str) for k, v in data.items())
        assert all(isinstance(v, dict) for k, v in data.items())
        assert data['simple_001-0'] is not None
        assert len(data['simple_001-0']) == SIMPLE_001_COMPLETE_MEASURES


class TestFilesHandling:
    orch = Orchestrator({"lang": "en"})

    def test_cha_broken_file(self):
        path1 = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
        path2 = TEST_DATA_PATH + "cha_files/broken_001-0.cha"
        data = self.orch.run_pipeline([path1, path2])

        assert isinstance(data, dict)
        assert len(data) == 1
        assert "broken_001-0" not in data
        assert data['simple_001-0'] is not None
        assert len(data['simple_001-0']) == SIMPLE_001_COMPLETE_MEASURES

    def test_cha_with_directory(self):
        path = TEST_DATA_PATH + 'cha_files'
        data = self.orch.run_pipeline(path)

        assert isinstance(data, dict)
        assert len(data) == 2
        assert all(isinstance(k, str) for k, v in data.items())
        assert all(isinstance(v, dict) for k, v in data.items())
        assert data['simple_001-0'] is not None
        assert len(data['simple_001-0']) == SIMPLE_001_COMPLETE_MEASURES
        assert data['simple_002-0'] is not None
        assert len(data['simple_002-0']) == SIMPLE_001_COMPLETE_MEASURES


class TestMeasures:
    orch = Orchestrator({"lang": "en"})

    def test_orchestrator_run_measures(self):
        path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
        data = self.orch.run_measures([path], ["disfluencies", "errors", "pos_distribution"])

        assert isinstance(data, dict)
        assert len(data) == 1
        assert all(isinstance(k, str) for k, v in data.items())
        assert all(isinstance(v, dict) for k, v in data.items())
        assert data['simple_001-0'] is not None
        assert len(data['simple_001-0']) == 13

    def test_measures_with_modification(self):
        path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
        self.orch.config = {"lang": "en", "postagging_corrections": False}

        with patch.object(NlpProcessing, '_adjust_pos_tags', wraps=NlpProcessing._adjust_pos_tags) as mock_method:
            data = self.orch.run_measures([path], ["disfluencies", "errors", "pos_distribution"])
            mock_method.assert_not_called()

        assert isinstance(data, dict)
        assert len(data) == 1
        assert all(isinstance(k, str) for k, v in data.items())
        assert all(isinstance(v, dict) for k, v in data.items())
        assert data['simple_001-0'] is not None
        assert len(data['simple_001-0']) == 13


class TestOrchestratorUtils:
    orch = Orchestrator({"lang": "en"})

    unit = Unit({
        "name": "measure1",
        "description": "Description3",
        "dependencies": ["transformation2::param_one:True"],
        "call": "",
        "parameters": []
    }, UnitType.MEASURE)
    parameters_path = path.join(CURRENT_DIR, 'test_parameters.json')

    def test_get_dependencies_and_update_config_no_params(self):
        with patch("usagefeatureextraction.dynexec.Orchestrator.DEPENDENCY_FILE", self.parameters_path):
            orch = Orchestrator({"lang": "en"})
            dependencies = orch._get_dependencies_and_update_config(self.unit)

        assert dependencies is not None
        assert orch.config is not None
        assert orch.config['param_one'] is True
        assert len(orch.config) == 2
        assert isinstance(dependencies, list)
        assert dependencies[0].name == "transformation1"
        assert dependencies[1].name == "transformation2"
        assert dependencies[2].name == "measure1"
        assert all(isinstance(item, Unit) for item in dependencies)

    def test_get_dependencies_and_update_config_with_params(self):
        with patch("usagefeatureextraction.dynexec.Orchestrator.DEPENDENCY_FILE", self.parameters_path):
            orch = Orchestrator({"lang": "en", "param_one": False})
            dependencies = orch._get_dependencies_and_update_config(self.unit)

        assert dependencies is not None
        assert orch.config is not None
        assert orch.config['param_one'] is False
        assert len(orch.config) == 2
        assert isinstance(dependencies, list)
        assert dependencies[0].name == "transformation1"
        assert dependencies[1].name == "transformation2"
        assert dependencies[2].name == "measure1"
        assert all(isinstance(item, Unit) for item in dependencies)

    def test_extract_tasks(self):
        tasks_list = self.orch._extract_tasks(["cha", "lexicon", "pos_distribution"])

        assert tasks_list is not None
        assert isinstance(tasks_list, list)
        assert all(isinstance(item, list) for item in tasks_list)
        assert len(tasks_list) == 3
        assert len(tasks_list[0]) == 1
        assert len(tasks_list[1]) == 2
        assert len(tasks_list[2]) == 2

    def test_find_reader_cha(self):
        path = TEST_DATA_PATH + "cha_files/simple_001-0.cha"
        reader = self.orch._find_reader(path)

        assert isinstance(reader, Unit)
        assert reader.utype.name == 'READER'
        assert reader.name == 'cha'

    def test_find_reader_text(self):
        path = TEST_DATA_PATH + "text_files/simple_text.txt"
        reader = self.orch._find_reader(path)

        assert isinstance(reader, Unit)
        assert reader.utype.name == 'READER'
        assert reader.name == 'text'

    def test_get_measure_names_subclass(self):
        names = self.orch.get_measure_names("disfluencies")

        assert names is not None
        assert len(names) == 2
        assert names == ['nb_repetitions', 'nb_retracing']

    def test_get_measure_names_parentclass(self):
        names = self.orch.get_measure_names("lexical")

        assert names is not None
        assert len(names) == 26



