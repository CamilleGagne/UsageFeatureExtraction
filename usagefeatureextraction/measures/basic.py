import os

from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface


class Taille(SourceReaderInterface):

    def calculate(self, text: str, config: {}) -> {}:
        """
        Mesure bullshit pour prototyper

        :param text:
        :param config:
        :return:
        """
        return {"taille": len(text.split())}
