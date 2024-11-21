from os import path
import json
from os import path
from pydoc import locate
from pathlib import Path
from enum import Enum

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
        self.exec = None


class Orchestrator:

    def __init__(self, depend_file: str, config: {}):
        if not path.exists(depend_file):
            raise Exception(f"{depend_file} is not found!")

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
            raise Exception("Invalid pipeline configuration")

    @staticmethod
    def _validate(config) -> bool:
        """
        Sanity check on the configuration. Check if
            - All units must have unique name
            - All pipeline units should be found in transformations/measures/sources sections
            - Sources should always and only be at the start of a pipeline
            - Source code should be accessible for all units

        :param config: A json object with the units and pipeline configuration
        :return: True if everything checks out
        """
        return True

    def run_all(self, in_files: []) -> {}:
        """
        For a given list of text input, run every available measures.

        :param in_files: Array of source texts to analyze
        :return: All possible measures in a dict
        """
        stats = {}
        reader_ext = Path(in_files[0]).suffix

        # For the provided input type (file extension for now), get all the runnable pipelines
        runable_pl = self._find_pipelines(in_files[0])

        # Get the execution graph and run it, or run each pipeline
        for p in runable_pl:
            # Instantiate the units of this pipeline
            ex_pipeline = []
            ex_measures = []
            ex_readers = []

            for punit in p:
                u = self._get_unit(punit)
                if u.utype == UnitType.MEASURE:
                    ex_measures.append(u)
                elif u.utype == UnitType.READER:
                    ex_readers.append(u)
                else:
                    ex_pipeline.append(u)

            for file in in_files:
                # Find the correct reader and run it
                #data = self._run_unit(ex_pipeline[0], file)
                data = self._run_unit([u for u in ex_readers if reader_ext in u.extension][0], file)

                # Run all transformations
                for u in ex_pipeline[1:]:
                    data = self._run_unit(u, data)

                # Get all measures
                for m in ex_measures:
                    stats.update(self._run_unit(m, data))

        return stats

    def _find_pipelines(self, file_path: str) -> []:
        """
        Find all the pipeline for which there is one reader that supports the required file extension.
        :param file_path: File to process, on ly the extension is used
        :return: Selecte pipelines
        """
        if not path.isfile(file_path):
            logger.error(f"Input file {file_path} is not a file, pipeline processing cancelled.")
            return []

        ext = Path(file_path).suffix

        return [p for p in self.pipelines for u in p if u in self.sources and ext in self.sources[u].extension.split("|")]

    def _get_unit(self, unit_name: str) -> Unit:
        """
        Find the target unit and instantiate it, if needed
        :param unit_name:
        :return:
        """
        unit = (self.sources | self.transformations | self.measures)[unit_name]
        if not unit.exec:
            unit.exec = locate(unit.call)

        return unit

    def _run_unit(self, u: Unit, data_in):
        if u.utype == UnitType.READER:
            return getattr(u.exec, "read")(None, data_in, self.config)
        elif u.utype == UnitType.TRANSFORM:
            return getattr(u.exec, "execute")(None, data_in, self.config)
        elif u.utype == UnitType.MEASURE:
            return getattr(u.exec, "calculate")(None, data_in, self.config)

    def run_measure(self, in_files: [], measures:[]) -> {}:
        """
        Get the result of a given list of measures applied to a list of inputs.

        :param in_files: Array of source texts to analyze
        :param measures: list of measure to calculate
        :return: All measure's results
        """
        # Find the provided measures in the pipeline definitions

        # Get the execution graph and run it, of simply run each pipeline

        return {}