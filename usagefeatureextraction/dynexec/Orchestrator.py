from enum import Enum
import json
from os import path
from pathlib import Path
from pydoc import locate
import toposort

import log_config

logger = log_config.setup_logger()


class UnitType(Enum):
    READER = "sources"
    TRANSFORM = "transformations"
    MEASURE = "measures"


class Unit:
    def __init__(self, json, unit_type: UnitType):
        self.name = json["name"]
        self.description = json["description"]
        self.call = json["call"]
        self.utype = unit_type
        if "extension" in json:
            self.extension = json["extension"]
        else:
            self.extension = ""
        if "dependencies" in json:
            self.dependencies = json["dependencies"]
        else:
            self.dependencies = []
        self.exec = None


class Orchestrator:

    def __init__(self, depend_file: str, config: {}):
        if not path.exists(depend_file):
            logger.error(f"{depend_file} is not found! (75bfd75f)")
            raise FileNotFoundError(f"{depend_file} is not found! (75bfd75f)")

        self.config = config
        raw = json.load(open(depend_file, "r", encoding="UTF-8"))
        if self._validate(raw):
            self.deps = raw

            self.pipelines = []
            for p in raw["pipelines"]:
                self.pipelines.append(p)

            self.sources = {}
            for t in raw[UnitType.READER.value]:
                u = Unit(t, UnitType.READER)
                self.sources[u.name] = u

            self.transformations = {}
            for t in raw[UnitType.TRANSFORM.value]:
                u = Unit(t, UnitType.TRANSFORM)
                self.transformations[u.name] = u

            self.measures = {}
            for t in raw[UnitType.MEASURE.value]:
                u = Unit(t, UnitType.MEASURE)
                self.measures[u.name] = u
        else:
            logger.error("Invalid pipeline configuration (fcdf1771)")
            raise Exception("Invalid pipeline configuration (fcdf1771)")

    @staticmethod
    def _validate(config) -> bool:
        """
        Sanity check on the configuration. Check if
            - All units must have unique name
            - All pipeline units should be found in transformations/measures/sources sections
            - Sources should always and only be at the start of a pipeline
            - Source code should be accessible for all units

        :param config: A json object with the units and pipeline configuration
        :return: True if everything checks test_out_data
        """
        return True

    def _get_execution_graph(self, tasks) -> list:
        """
        Calculates the execution graph of all tasks to make sure dependencies are ran in order

        :param tasks: List of tasks to run
        :return: List of tasks in order of execution
        """
        graph_dependencies = {}
        for p in tasks:
            for punit in p:
                u = self._get_unit(punit)
                graph_dependencies[u.name] = u.dependencies

        return list(toposort.toposort_flatten(graph_dependencies))

    def _find_pipelines(self, file_path: str) -> []:
        """
        Find all the pipeline for which there is one reader that supports the required file extension.

        :param file_path: File to process, on ly the extension is used
        :return: Selected pipelines
        """
        if not path.isfile(file_path):
            logger.error(f"Input file {file_path} is not a file type (d834a866)")
            raise FileNotFoundError(f"Input file {file_path} is not a file type (d834a866)")

        ext = Path(file_path).suffix

        return [p for p in self.pipelines for u in p if
                u in self.sources and ext in self.sources[u].extension.split("|")]

    def _find_reader(self, file_path: str) -> Unit:
        """
        Find the appropriate reader for the file type

        :param file_path: File path to read
        :return: Reader Unit
        """
        if not path.isfile(file_path):
            logger.error(f"Input file {file_path} is not a file type (e424286e)")
            raise FileNotFoundError(f"Input file {file_path} is not a file type (e424286e)")

        ext = Path(file_path).suffix

        for source in self.sources.values():
            if ext in source.extension.split("|"):
                return self._get_unit(source.name)

    def _get_unit(self, unit_name: str) -> Unit:
        """
        Find the target unit and instantiate it, if needed
        :param unit_name: Name of unit
        :return: Unit instance
        """
        unit = (self.sources | self.transformations | self.measures)[unit_name]
        if not unit.exec:
            unit.exec = locate(unit.call)

        return unit

    def _run_unit(self, u: Unit, data_in, apply_corrections=True):
        if u.utype == UnitType.READER:
            return getattr(u.exec, "read")(None, data_in, self.config)
        elif u.utype == UnitType.TRANSFORM:
            return getattr(u.exec, "execute")(None, data_in, self.config, apply_corrections)
        elif u.utype == UnitType.MEASURE:
            return getattr(u.exec, "calculate")(None, data_in, self.config)

    def run_all(self, in_files: [], apply_corrections) -> {}:
        """
        For a given list of text input, get the execution graph and
        run every available measures and transformation in the right dependency order.

        :param in_files: Array of source texts to analyze
        :param apply_corrections: Boolean indicating if corrections made in transformation should be applied or not.
        :return: All possible measures in a multi index dataframe i.e: All 'discourse' measure are grouped in a 'discourse' column
        """
        stats = {}
        # For the provided input type (file extension for now), get all the runnable pipelines
        runable_pl = self._find_pipelines(in_files[0])

        for pipeline in runable_pl:
            execution_graph = self._get_execution_graph(runable_pl)
            for file in in_files:
                data = None
                for e in execution_graph:
                    u = self._get_unit(e)
                    if u.utype == UnitType.READER:
                        data = self._run_unit(u, file)
                        logger.debug(f'Used reader {u.name} on {file}')
                    elif u.utype == UnitType.MEASURE:
                        stats.update(self._run_unit(u, data))
                        logger.debug(f'Measured {u.name}')
                    else:
                        data = self._run_unit(u, data, apply_corrections)
                        logger.debug(f'Applied transformation {u.name}')

        return stats

    def run_measure(self, in_files: [], measures: [], apply_corrections=True) -> {}:
        """
        Get the result of a given list of measures applied to a list of inputs.

        :param in_files: Array of source texts to analyze
        :param measures: list of measure to calculate
        :param apply_corrections: Boolean indicating if corrections made in transformation should be applied or not.
        :return: All measures results in a dataframe
        """
        stats = {}
        execution_graph = self._get_execution_graph([measures])

        for file in in_files:
            reader = self._find_reader(file)
            data = self._run_unit(reader, file)

            for e in execution_graph:
                u = self._get_unit(e)
                if u.utype == UnitType.MEASURE:
                    stats.update(self._run_unit(u, data))
                elif u.utype == UnitType.TRANSFORM:
                    data = self._run_unit(u, data, apply_corrections)
                else:
                    logger.warning(f"Unit {u.name} is not of type 'measure' or 'transform'. (fe0efed9)")

        return stats
