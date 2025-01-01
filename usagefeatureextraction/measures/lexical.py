from abc import ABC
from collections import Counter
import math
import noisy_speech_eval as nse

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
import usagefeatureextraction.utils as utils
import log_config

logger = log_config.setup_logger()


class Disfluencies(MeasureInterface, ABC):

    def calculate(self, data, config: {}) -> {}:
        measures = {
            'nb_repetitions': Disfluencies._count_repetitions(data),
            'nb_retracing': data.count_retraced_sequences()
        }

        return measures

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
        diversity = Diversity(data)
        hapax_legomena, hapax_dislegomena = diversity._calculate_hapax()

        measures = {
            "brunet_index": diversity._calculate_brunet_index(),
            "entropy": diversity._calculate_entropy(),
            "hapax_legomena": hapax_legomena,
            "hapax_dislegomena": hapax_dislegomena,
            "honore_r": diversity._calculate_honore_r(hapax_legomena),
            "sichel_s": diversity._calculate_sichel_s(hapax_legomena),
            "ttr": diversity._calculate_ttr(hapax_legomena),
            "yule_k": diversity._calculate_yule_k()
        }

        return measures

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

        numerator = math.log(self.word_count)
        denominator = 1 - (hapax_legomena / self.vocabulary_size)

        if denominator > 0:
            return round(100 * (numerator / denominator), 3)

    def _calculate_ttr(self, hapax_legomena):
        return round(hapax_legomena / self.vocabulary_size, 3)

    def _calculate_yule_k(self):
        # lexical diversity
        values = self.word_frequencies.values()
        n = sum(values)
        n2 = sum([i ** 2 for i in values])

        if n > 0:
            return round(10000 * ((n2 - n) / (n ** 2)) - (1 / n), 3)

    def _calculate_sichel_s(self, hapax_dislegomena):
        return round(hapax_dislegomena / self.vocabulary_size, 3)

    def _calculate_entropy(self):
        return round(-sum(
            count / self.vocabulary_size * math.log(count / self.vocabulary_size, 2) for count in
            self.word_frequencies.values()), 3)


class Errors(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        measures = {
            "abandoned_utterances": data.count_abandoned_utterances(),
            "agrammatic_utterances": data.count_agrammatic_utterances(),
            "disfluency_errors": data.count_dysfluency_errors(),
            "generic_errors": data.count_generic_errors(),
            "neologism": data.count_neologisms(),
            "phonological_errors": data.count_phonological_errors(),
            "semantic_errors": data.count_semantic_errors(),
            "morphological_errors": data.count_morphological_errors(),
        }

        return measures


class Fragments(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        measures = {
            "nb_incomplete_words": Fragments._count_incomplete_words(data),
            "nb_incomplete_sentences": data.count_abandoned_utterances(),
            "nb_interjections": Fragments._count_interjections(data, config)
        }

        return measures

    # TODO: & tout seul n'est pas pris en charge et devrait l'etre
    @staticmethod
    def _count_incomplete_words(data) -> int:
        nb_incomplete_words = 0
        for ut in data.utterances:
            for t in ut.tokens:
                if t.token_type == nse.TokenType.PHONOLOGICAL_FRAGMENT:
                    nb_incomplete_words += 1

        return nb_incomplete_words

    # TODO: implementer Communicators dans NSE (interjection est maintenant communicator)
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
        measures = {
            "closed_class_words": data.count_closed_class_words(),
            "mean_length_utterance": data.mean_length_of_utterance(),
            "nouns": data.count_nouns(),
            "open_class_words": data.count_open_class_words(),
            "pronouns": data.count_pronouns(),
            "terminator_count": data.count_utterance_terminators(),
            "word_count": data.count_words(),
            "words_per_minute": data.words_per_minute()
        }

        return measures
