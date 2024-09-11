from usagefeatureextraction.dynexec.TransformationInterface import TransformationInterface


class Capitalize(TransformationInterface):

    def execute(self, text: str, config: {}) -> str:
        if text:
            return str(text[0]).upper() + text[1:]

        return text

