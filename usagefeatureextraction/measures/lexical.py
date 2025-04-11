from abc import ABC
from collections import Counter
import math
import noisy_speech_eval as nse

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface, LexicalNames as ln
from usagefeatureextraction.dynexec.Orchestrator import UfeExceptions
from .. import log_config, utils

logger = log_config.setup_logger()


class Disfluencies(MeasureInterface, ABC):

    def calculate(self, data, config: {}) -> {}:
        try:
            measures = {
                ln.nb_repetitions.name: Disfluencies._count_repetitions(data),
                ln.nb_retracing.name: data.count_retraced_sequences()
            }

            return measures
        except Exception as e:
            raise UfeExceptions(str(e), "Disfluencies", "cc50")

    @staticmethod
    def _count_repetitions(data) -> int:
        nb_repetitions = 0
        for ut in data.utterances:
            for marker in ut.markers:
                if marker.marker_type == nse.MarkerType.REPETITION:
                    nb_repetitions += 1

        return nb_repetitions


class Diversity(MeasureInterface, ABC):
    def __init__(self, data):
        self.words = [word.text for utt in data.utterances for word in utt.verbatim_tokens if
                      word.token_type == nse.TokenType.WORD]
        self.word_frequencies = Counter(self.words)
        self.word_count = data.count_words()
        self.vocabulary_size = len(self.word_frequencies)

        if self.word_count <= 0 or self.vocabulary_size <= 0:
            logger.error("Could not retrieve word count or vocabulary size (cdf29cc8)")
            raise Exception("Word_count and vocabulary_size must be greater than 0 (cdf29cc8)")

    def calculate(self, data, config: {}) -> {}:
        try:
            diversity = Diversity(data)
            hapax_legomena, hapax_dislegomena = diversity._calculate_hapax()

            measures = {
                ln.brunet_index.name: diversity._calculate_brunet_index(),
                ln.entropy.name: diversity._calculate_entropy(),
                ln.hapax_legomena.name: hapax_legomena,
                ln.hapax_dislegomena.name: hapax_dislegomena,
                ln.honore_r.name: diversity._calculate_honore_r(hapax_legomena),
                ln.sichel_s.name: diversity._calculate_sichel_s(hapax_legomena),
                ln.ttr.name: diversity._calculate_ttr(hapax_legomena),
                ln.yule_k.name: diversity._calculate_yule_k()
            }

            return measures
        except Exception as e:
            raise UfeExceptions(str(e), "Diversity", "01c4")

    def _calculate_hapax(self) -> {}:
        """
        hapax_legomena: Words that appear only once.
        hapax_dislegomena: Words that appear twice.
        """
        hapax_legomena = 0
        hapax_dislegomena = 0
        for (lemma, count) in self.word_frequencies.items():
            if count == 1:
                hapax_legomena += 1
            if count == 2:
                hapax_dislegomena += 1

        return hapax_legomena, hapax_dislegomena

    def _calculate_brunet_index(self):
        """
        Measure of lexical richness that uses the number of words and the size of the vocabulary

        :return: Brunet's Index
        """
        return round(self.word_count ** self.vocabulary_size ** (-0.172), 3)

    def _calculate_honore_r(self, hapax_legomena):
        """
        Measure of lexical richness/lexical diversity that uses the total number of unique words,
        the size of the vocabulary and the number of words that occur only once in the text.

        :param hapax_legomena: Words that appear only once.
        :return: Honore R
        """

        numerator = math.log(self.word_count)
        denominator = 1 - (hapax_legomena / self.vocabulary_size)

        if denominator > 0:
            return round(100 * (numerator / denominator), 3)

    def _calculate_ttr(self, hapax_legomena):
        """
        Type Token Ratio is a measure of lexical diversity that uses the total number of unique words
        and the total number of words in the text.
        :param hapax_legomena: Words that appear only once.
        :return: TTR
        """
        return round(hapax_legomena / self.vocabulary_size, 3)

    def _calculate_yule_k(self):
        """
        Measure of vocabulary richness that uses the frequency of words in the text.
        :returns: Yule's measure
        """
        values = self.word_frequencies.values()
        n = sum(values)
        n2 = sum([i ** 2 for i in values])

        if n > 0:
            return round(10000 * ((n2 - n) / (n ** 2)) - (1 / n), 3)

    def _calculate_sichel_s(self, hapax_dislegomena):
        """
        Measure of lexical richness that uses the number of words that appear twice.

        :param hapax_dislegomena: Number of words that appear twice
        :return: Sichel's S
        """
        return round(hapax_dislegomena / self.vocabulary_size, 3)

    def _calculate_entropy(self):
        """
        Measure of randomness in a text that uses the frequency distribution of words.

        :return: Shannon's entropy
        """
        return round(-sum(
            count / self.vocabulary_size * math.log(count / self.vocabulary_size, 2) for count in
            self.word_frequencies.values()), 3)


class Errors(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        try:
            measures = {
                ln.agrammatic_utterances.name: data.count_agrammatic_utterances(),
                ln.disfluency_errors.name: data.count_dysfluency_errors(),
                ln.generic_errors.name: data.count_generic_errors(),
                ln.neologism.name: data.count_neologisms(),
                ln.phonological_errors.name: data.count_phonological_errors(),
                ln.semantic_errors.name: data.count_semantic_errors(),
                ln.morphological_errors.name: data.count_morphological_errors(),
            }

            return measures
        except Exception as e:
            raise UfeExceptions(str(e), "Errors", "fcf6")


class Fragments(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        try:
            measures = {
                ln.nb_incomplete_words.name: Fragments._count_incomplete_words(data),
                ln.nb_incomplete_sentences.name: data.count_abandoned_utterances(),
                ln.nb_interjections.name: Fragments._count_interjections(data, config)
            }

            return measures
        except Exception as e:
            raise UfeExceptions(str(e), "Fragments", "bf7d")

    @staticmethod
    def _count_incomplete_words(data) -> int:
        nb_incomplete_words = 0
        for ut in data.utterances:
            for t in ut.tokens:
                if t.token_type == nse.TokenType.PHONOLOGICAL_FRAGMENT:
                    nb_incomplete_words += 1

        return nb_incomplete_words

    @staticmethod
    def _count_interjections(data, config) -> int:
        nb_interjections = 0
        interjections_list = utils.get_list_items(config, 'interjections.json')

        for ut in data.utterances:
            for t in ut.tokens:
                # Calculates interjections as per CHAT format
                if t.token_type == nse.WordType.INTERJECTION:
                    nb_interjections += 1
                elif t.text in interjections_list:
                    nb_interjections += 1

        return nb_interjections


class Lexicon(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        try:
            word_count = data.count_words()
            closed_class_words = data.count_closed_class_words()
            nouns = data.count_nouns()
            open_class_words = data.count_open_class_words()
            pronouns = data.count_pronouns()
            terminator_count = data.count_utterance_terminators()

            if word_count > 0:
                return {
                    ln.closed_class_words_ratio.name: round(closed_class_words / word_count, 2),
                    ln.nouns_ratio.name: round(nouns / word_count, 2),
                    ln.open_class_words_ratio.name: round(open_class_words / word_count, 2),
                    ln.pronouns_ratio.name: round(pronouns / word_count, 2),
                    ln.terminator_ratio.name: round(terminator_count / word_count, 2),
                    ln.word_count.name: word_count,
                }
            else:
                return {}
        except Exception as e:
            raise UfeExceptions(str(e), "Lexicon", "a360")
