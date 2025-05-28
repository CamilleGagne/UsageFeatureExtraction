from concurrent.futures import ThreadPoolExecutor
from enum import Enum
from os import path, listdir
from os.path import join
from pathlib import Path
from pydoc import locate
from tabulate import tabulate
import copy
import json

import usagefeatureextraction.dynexec.MeasureInterface as mi
from .. import log_config

logger = log_config.setup_logger()

DEPENDENCY_FILE = path.join(path.dirname(__file__), 'dependencies.json')


class UfeExceptions(Exception):
    def __init__(self, message, location, error_code):
        self.message = message
        self.location = location
        self.error_code = error_code
        super().__init__(self.message)

    def __str__(self):
        return f"Error in {self.location} at {self.error_code} : {self.message} "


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
        self.stats = {}
        self.nlp_pipeline = []

        # Read dependency file
        raw = json.load(open(DEPENDENCY_FILE, "r", encoding="UTF-8"))

        # If user made their own pipelines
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

    @staticmethod
    def get_measure_names(name):
        try:
            class_name = name.lower().capitalize() + "Names"
            class_name = getattr(mi, class_name)
            return list(class_name.__members__.keys())
        except AttributeError as e:
            logger.error(f"Measure '{e.name}' does not exist.")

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
        nlp_tasks = ["pos_distribution", "coreferences", "syntactic_complexity", "pauses"]
        index = {key: None for key in nlp_tasks}
        for idx, punit in enumerate(pipeline):
            u = self._get_unit(punit)
            if punit in index:
                index[punit] = idx

            if u.dependencies:
                tasks.append(self._get_dependencies_and_update_config(u))
            else:
                tasks.append([u])

        if any(t in pipeline for t in nlp_tasks):
            tasks = self._consolidate_transformations(tasks, index)

        return tasks

    def _consolidate_transformations(self, tasks, idx):
        """
        pos_distribution, coreferences and constituents use Stanza's pipeline. We consolidate them to call one
        Stanza pipeline to extract all the information instead of 3
        :param tasks: List of tasks with their dependencies
        :idx: Dictionary of indexes of the task that can be consolidated.
        :return: Consolidated tasks list
        """
        if all(v is None for v in idx.values()):
            return tasks

        # We always need postagging, so we add it here and will attach the other dependencies to it.
        new_task = [self._get_unit('postagging')]
        self.nlp_pipeline = "tokenize, pos"

        for k, v in idx.items():
            if v is not None:
                new_task.extend(t for t in tasks[v] if t.utype.name != "TRANSFORM")
                if k == 'coreferences':
                    # Stanza coreference pipeline = "tokenize,coref"
                    self.nlp_pipeline += ',coref'
                if k == 'syntactic_complexity':
                    # Stanza constituency pipeline = "tokenize,pos,constituency"
                    # Stanza dependency pipeline = "tokenize,mwt,pos,lemma,depparse"
                    pipe_item = self.nlp_pipeline.split(",")
                    pipe_item.insert(1, 'mwt')
                    self.nlp_pipeline = ",".join(pipe_item)+',lemma,depparse,constituency'

        idx_to_remove = sorted([value for value in idx.values() if value is not None], reverse=True)
        for index in idx_to_remove:
            tasks.pop(index)

        tasks.append(new_task)

        return tasks

    def _find_reader(self, file_info: str) -> Unit:
        """
        Find the appropriate reader for a given file type.

        :param file_info: File path to read
        :return: Reader Unit
        """
        if path.isfile(file_info):
            ext = Path(file_info).suffix

            for source in self.sources.values():
                if ext in source.extension.split("|"):
                    return self._get_unit(source.name)
        else:
            # Find reader using file type
            logger.error(f"Input file {file_info} is not a file type or a pipeline (e424286e)")
            raise FileNotFoundError(f"Input file {file_info} is not a file type (e424286e)")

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
            return getattr(u.exec, "execute")(None, data_in, self.config, self.nlp_pipeline)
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
        stat_list = []
        with ThreadPoolExecutor() as executor:
            future_to_task = {executor.submit(self._execute_tasks, task, session): task for task in tasks_list}

            for future in future_to_task:
                task_name = future_to_task[future][0].name
                try:
                   stat_list.append(future.result())
                except Exception as e:
                    raise e if isinstance(e, UfeExceptions) else UfeExceptions(f"Error measuring {task_name}", e,
                                                                               "(9e7a)")
        stats = {}
        for stat in stat_list:
            stats.update(stat)

        return stats

    def _execute_measures(self, in_files, tasks):
        """
        Executes specific measures for all the files provided.
        :param in_files: List of input files.
        :param tasks: List of tasks.
        """
        logger.info("Starting the pipeline")
        errors = {}
        for file in in_files:
            filename = Path(file).stem
            if filename.startswith("."):
                continue

            try:
                reader = self._find_reader(file)
                session = self._run_unit(reader, file)
                stat = self._execute_pipeline(tasks, session)

                logger.info(f"Executed measures for file {filename}")
                if filename in self.stats:
                    self.stats[filename].update(stat)
                else:
                    self.stats.update({filename: stat})
            except UfeExceptions as e:
                errors.update({filename: str(e)})

        if len(errors) > 0:
            logger.error("\n%s", tabulate(errors.items(), tablefmt="plain"))

    @staticmethod
    def _retrieve_file_list(files: list[str] | str) -> []:
        """
        Retrieves file paths from a list.
        :param files: List of files or directory containing files to extract
        :returns: List of file paths.
        """
        if isinstance(files, str):
            if path.isdir(files):
                return [join(files, f) for f in listdir(files) if path.isfile(join(files, f))]
        else:
            return files

    def run_pipeline(self, files: list[str] | str, pipeline_names: list[str] | None = None) -> {}:
        """
        Executes the pipelines passed in pipeline_names. If no name is provided, the function executes every pipeline.

        :param files: Array of source files to analyze or path containing the source files.
        :param pipeline_names: Names of the pipelines to execute.
        :return: Dictionary of all measures calculated for each file.
        """
        in_files = self._retrieve_file_list(files)
        if pipeline_names is None:
            pipeline_names = [p["name"] for p in self.pipelines]

        for pipeline in self.pipelines:
            if pipeline['name'] in pipeline_names:
                tasks_list = self._extract_tasks(pipeline['measures'])
                try:
                    self._execute_measures(in_files, tasks_list)
                except UfeExceptions as e:
                    logger.error(str(e), "Run pipeline", "948f")

        return self.stats

    def run_measures(self, files: list[str] | str, measures: []) -> {}:
        """
        Get the result of a given list of measures applied to a list of inputs.

        :param files: Array of files to analyze or path containing the source files.
        :param measures: List of measure to calculate.
        :return: Dictionary containing measures fo reach file.
        """
        tasks_list = self._extract_tasks(measures)
        in_files = self._retrieve_file_list(files)
        self._execute_measures(in_files, tasks_list)

        return self.stats
