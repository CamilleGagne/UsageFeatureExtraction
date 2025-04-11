from collections import Counter

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface, MorphosyntaxNames as mn
from usagefeatureextraction.dynexec.Orchestrator import UfeExceptions


class Distribution(MeasureInterface):
    def calculate(self, session, config: {}) -> {}:
        try:
            upos_measures = Distribution._calculate_pos_distribution(session)
            return upos_measures
        except Exception as e:
            raise UfeExceptions(str(e), "Distribution", "b257")

    @staticmethod
    def _calculate_pos_distribution(session) -> {}:
        """
        Calculates the frequencies of pos tags and their ratios. Creates two dictionaries and appends a suffix
        according to the measure.

        :param session: Session object containing the pos tags.
        :returns: Dictionary of pos frequencies and pos ratios.
        """
        upos_freq = Counter(
            str(vt.pos) + mn._freq.name for utterance in session.utterances for vt in utterance.verbatim_tokens)
        number_words = session.count_words()
        ratios = {k[:-5] + mn._ratio.name: round(v / number_words, 3) for (k, v) in upos_freq.items()}

        return upos_freq | ratios


