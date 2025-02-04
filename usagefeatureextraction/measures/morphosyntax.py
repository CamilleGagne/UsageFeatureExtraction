from collections import Counter

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface


class Distribution(MeasureInterface):
    def calculate(self, document, config: {}) -> {}:
        upos_measures = Distribution._calculate_pos_distribution(document)
        return upos_measures

    @staticmethod
    def _calculate_pos_distribution(document) -> {}:
        """
        Calculates the frequencies of pos tags and their ratios. Creates two dictionaries and appends a suffix
        according to the measure.

        :param document: Stanza document containing the pos tags
        :returns: Dictionary of pos frequencies and pos ratios
        """
        upos_freq = Counter(word.upos+"_freq" for sentence in document.sentences for word in sentence.words)
        ratios = {k[:-5]+"_ratio": round(v / document.num_words, 3) for (k, v) in upos_freq.items()}

        return upos_freq | ratios
