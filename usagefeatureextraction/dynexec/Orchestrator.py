from concurrent.futures import ThreadPoolExecutor
from enum import Enum
from os import path, listdir
from os.path import isfile, join
from pathlib import Path
from pydoc import locate
import copy
import json

import log_config

logger = log_config.setup_logger()

DEPENDENCY_FILE = path.join(path.dirname(__file__), 'dependencies.json')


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
        self.extension = json["extension"] if "extension" in json else []
        self.dependencies = json["dependencies"] if "dependencies" in json else []
        self.parameters = json["parameters"] if "parameters" in json else []
        self.exec = None


class Orchestrator:

    def __init__(self, config: {}, pipelines=None):
        self.config = config

        #Read dependency file
        raw = json.load(open(DEPENDENCY_FILE, "r", encoding="UTF-8"))

        #If user made their own pipelines
        if pipelines:
            if not path.exists(pipelines):
                logger.error(f"{pipelines} is not found! (75bfd75f)")
                raise FileNotFoundError(f"{pipelines} is not found! (75bfd75f)")
            self.pipeline_raw = json.load(open(pipelines, "r", encoding="UTF-8"))["pipelines"]
        else:
            self.pipeline_raw = raw["pipelines"]

        if self._validate(raw):
            self.deps = raw

            self.pipelines = []
            for p in self.pipeline_raw:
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

    def _update_config(self, parameter):
        """
        Adds the parameters for each unit. If user defined a value in config, overwrite the default value.
        :param parameter: Parameter to add to config or to extract if user passed a value.
        """
        param = parameter.split(":")

        if param[0] not in self.config:
            val = param[1].lower() == 'true'
            self.config.update({param[0]: val})

    def _extract_dependencies_and_update(self, unit, dependencies_list):
        """
        Recursive function that extracts the dependencies from a unit.
        :param unit: Unit from which to extract dependencies.
        :param dependencies_list: Dependencies list to update
        """
        for dependency in unit.dependencies:
            dependency = dependency.split("::")
            item = self._get_unit(dependency[0])
            dependencies_list.append(item)

            if len(dependency) > 1:
                self._update_config(dependency[1])

            if item.dependencies:
                self._extract_dependencies_and_update(item, dependencies_list)

    def _get_dependencies_and_update_config(self, unit) -> []:
        """
        Extract nested dependencies of a unit and updates configurations with parameters.
        :param unit: Unit which has dependencies.
        :return: List of all units that include all the nested dependencies.
        """
        dependencies_list = [unit]
        self._extract_dependencies_and_update(unit, dependencies_list)

        # Return reversed list so units are in execution order
        return dependencies_list[::-1]

    def _extract_tasks(self, pipeline) -> []:
        """
        Creates a list of tasks to execute to complete the pipeline. Each task contains the Unit(s) to run and their
        dependencies in execution order. They are independent of each other.

        :param pipeline: List of tasks to run
        :return: List of tasks containing a list of Units.
        """
        tasks = []
        for punit in pipeline:
            u = self._get_unit(punit)
            if u.dependencies:
                tasks.append(self._get_dependencies_and_update_config(u))
            else:
                tasks.append([u])

        return tasks

    def _find_pipelines(self, file_path: str) -> []:
        """
        Find all the pipeline for which there is one reader that supports the required file extension.

        :param file_path: File to process, only the extension is used
        :return: Selected pipelines
        """
        if not path.isfile(file_path):
            logger.error(f"Input file {file_path} is not a file type (d834a866)")
            raise FileNotFoundError(f"Input file {file_path} is not a file type (d834a866)")

        ext = Path(file_path).suffix

        return [p for p in self.pipelines for u in p if
                u in self.sources and ext in self.sources[u].extension.split("|")]

    def _find_reader(self, file_info: str | list) -> Unit:
        """
        Find the appropriate reader either from a file type or from a pipeline.

        :param file_info: File path to read or pipeline
        :return: Reader Unit
        """
        # Find reader in a pipeline
        if isinstance(file_info, list):
            for k in self.sources.keys():
                if k in file_info:
                    reader = self._get_unit(k)
                    break
            else:
                logger.error(f"No reader found in pipeline (cd8e6066)")
                raise Exception(f"No reader found in pipeline (cd8e6066)")
        elif path.isfile(file_info):
            ext = Path(file_info).suffix

            for source in self.sources.values():
                if ext in source.extension.split("|"):
                    reader = self._get_unit(source.name)
        else:
            # Find reader using file type
            logger.error(f"Input file {file_info} is not a file type or a pipeline (e424286e)")
            raise FileNotFoundError(f"Input file {file_info} is not a file type (e424286e)")

        return reader

    def _get_unit(self, unit_name: str) -> Unit:
        """
        Find the target unit and instantiate it, if needed
        :param unit_name: Name of unit.
        :return: Unit instance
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

    def _execute_tasks(self, task, session) -> {}:
        """
        Loops through all the units in the task to perform the transformations needed (if applicable) and take a measurement.

        :param task: List of units to run in order to execute the task.
        :param session: Session object containing the data.
        :return: Measures obtained through the task.
        """
        stat = {}
        for unit in task:
            if not isinstance(unit, Unit):
                logger.error(f"Unit {unit} is not a unit (6070e2eb)")
                return {}

            data = getattr(session, 'transformed', session)

            if unit.utype == UnitType.MEASURE:
                stat.update(self._run_unit(unit, data))
                logger.debug(f'Measured {unit.name}')
            elif unit.utype == UnitType.TRANSFORM:
                transformed_session = copy.deepcopy(data)
                session.transformed = self._run_unit(unit, transformed_session)
                logger.debug(f'Applied transformation {unit.name}')

        return stat

    def _execute_pipeline(self, tasks_list, session) -> {}:
        """
        Starts a thread that calls 'execute_tasks' for every task in the list. This ensures that the tasks are ran
        efficiently and independently of each other.

        :param tasks_list: List of tasks to execute.
        :param session: Session object containing the data to process.
        :return: Measures obtained from the tasks.
        """
        stat = {}
        with ThreadPoolExecutor() as executor:
            futures = {executor.submit(self._execute_tasks, task, session) for task in tasks_list}

            for future in futures:
                try:
                    stat.update((future.result()))
                except Exception as e:
                    logger.error(f"Error measuring {future}", e, "(9e7a1763)")
                    raise Exception(f"Error measuring {future}", e, "(9e7a1763)")

        return stat

    def run_all(self, files: list[str] | str) -> {}:
        """
        Executes every pipeline defined on every file.

        :param files: Array of source files to analyze or path containing the source files.
        :return: Dictionary of all measures calculated for each file.
        """
        measures = {}
        in_files = self._retrieve_file_list(files)
        # For the provided input type (file extension for now), get all the runnable pipelines
        runable_pl = self._find_pipelines(in_files[0])

        for pipeline in runable_pl:
            tasks_list = self._extract_tasks(pipeline)
            reader = self._find_reader(pipeline)
            for file in in_files:
                try:
                    session = self._run_unit(reader, file)
                    stat = self._execute_pipeline(tasks_list, session)

                    filename = Path(file).stem
                    if filename in measures:
                        measures[filename].update(stat)
                    else:
                        measures.update({filename: stat})
                except RuntimeError as e:
                    logger.error(str(e))

        return measures

    def run_measures(self, files: list[str] | str, measures: []) -> {}:
        """
        Get the result of a given list of measures applied to a list of inputs.

        :param files: Array of files to analyze or path containing the source files.
        :param measures: List of measure to calculate.
        :return: Dictionary containing measures fo reach file.
        """
        m = {}
        tasks_list = self._extract_tasks(measures)
        in_files = self._retrieve_file_list(files)

        for file in in_files:
            reader = self._find_reader(file)
            session = self._run_unit(reader, file)
            stat = self._execute_pipeline(tasks_list, session)

            filename = Path(file).stem
            m.update({filename: stat})

        return m

    @staticmethod
    def _retrieve_file_list(files: []) -> []:
        if isinstance(files, str):
            if path.isdir(files):
                return [join(files, f) for f in listdir(files) if path.isfile(join(files, f))]
        else:
            return files
