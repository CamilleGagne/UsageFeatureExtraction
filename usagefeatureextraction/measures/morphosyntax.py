from collections import Counter

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
import usagefeatureextraction.utils as utils


class Distribution(MeasureInterface):
    def calculate(self, session, config: {}) -> {}:
        upos_measures = Distribution._calculate_pos_distribution(session)
        return upos_measures

    @staticmethod
    def _calculate_pos_distribution(session) -> {}:
        """
        Calculates the frequencies of pos tags and their ratios. Creates two dictionaries and appends a suffix
        according to the measure.

        :param session: Session object containing the pos tags.
        :returns: Dictionary of pos frequencies and pos ratios.
        """
        upos_freq = Counter(vt.pos + "_freq" for utterance in session.utterances for vt in utterance.verbatim_tokens)
        number_words = session.count_words()
        ratios = {k[:-5] + "_ratio": round(v / number_words, 3) for (k, v) in upos_freq.items()}

        return upos_freq | ratios


