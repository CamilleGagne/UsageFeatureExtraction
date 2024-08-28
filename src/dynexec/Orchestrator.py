from os import path
import json
from pydoc import locate


class Unit:
    def __init__(self, json):
        self.name = json["name"]
        self.description = json["description"]
        self.call = json["call"]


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

            self.transformations = {}
            for t in raw["transformations"]:
                u = Unit(t)
                self.transformations[u.name] = u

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
        :return: Alll possible meadures in a dict
        """
        # For the provided input type, get all pipelines
        # TODO: find all the path starting with this input type

        # Get the execution graph and run it, or run each pipeline
        # Here's an example of a single call by name with the transformations interface, using simple string as input
        for p in self.pipelines:
            for u in p:
                if u in self.transformations:
                    tran = self.transformations[u]
                    # import and load the target transformation class
                    unit = locate(tran.call)
                    for i in in_files:
                        # The result should be stored for the next transformation/measure call
                        txt = getattr(unit, "execute")(None, i, self.config)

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