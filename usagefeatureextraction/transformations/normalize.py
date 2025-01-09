import re
from noisy_speech_eval import Session

from usagefeatureextraction.dynexec.TransformationInterface import TransformationInterface


class Lexicon(TransformationInterface):

    def execute(self, data, config: {}, correction) -> Session:

        if config.get("lang") == 'fr':
            data = Lexicon._remove_leading_zero(data)

        return data

    @staticmethod
    def _remove_leading_zero(data) -> Session:
        """
        In the French transcripts, some words starts with the character '0'. We will remove it

        :param data: The document to modify
        :returns: The document without leading 0
        """
        p = re.compile(r'(\b0)([a-zA-ZÀ-ÿ0-9_-])')
        for ut in data.utterances:
            for vt in ut.verbatim_tokens:
                if p.match(vt.text):
                    vt.text = re.sub(p, r"\2", vt.text)

        return data
