from abc import ABC

import noisy_speech_eval as nse
from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
import usagefeatureextraction.utils as utils


class Disfluencies(MeasureInterface, ABC):

    def calculate(self, data, config: {}) -> {}:
        nb_repetitions = Disfluencies._count_repetitions(data)
        nb_retracing = data.count_retraced_sequences()

        return {'nb_repetitions': nb_repetitions, 'nb_retracing': nb_retracing}

    @staticmethod
    def _count_repetitions(data):
        nb_repetitions = 0
        for ut in data.utterances:
            for marker in ut.markers:
                if marker.marker_type == nse.MarkerType.REPETITION:
                    nb_repetitions += 1

        return nb_repetitions

class Errors(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        abandoned_utterances = data.count_abandoned_utterances()
        agrammatic_utterances = data.count_agrammatic_utterances()
        disfluency_errors = data.count_dysfluency_errors()
        generic_errors = data.count_generic_errors()
        neologism = data.count_neologisms()
        phonological_errors = data.count_phonological_errors()
        semantic_errors = data.count_semantic_errors()
        morphological_errors = data.count_morphological_errors()


        return {'abandoned_utterances': abandoned_utterances, 'agrammatic_utterances': agrammatic_utterances,
                'disfluency_errors':disfluency_errors, 'generic_errors': generic_errors,"neologism":neologism,
                'phonological_errors':phonological_errors, 'semantic_errors':semantic_errors,
                'morphological_errors':morphological_errors}


class Fragments(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        nb_incomplete_words = Fragments._count_incomplete_words(data)
        nb_incomplete_sentences = data.count_abandoned_utterances()
        nb_interjections = Fragments._count_interjections(data, config)

        return {'number_incomplete_words': nb_incomplete_words, 'number_incomplete_sentences': nb_incomplete_sentences,
                'number_interjections': nb_interjections}

    #TODO: & tout seul n'est pas pris en charge et devrait l'etre
    @staticmethod
    def _count_incomplete_words(data):
        nb_incomplete_words = 0
        for ut in data.utterances:
            for t in ut.tokens:
                if t.token_type == nse.TokenType.PHONOLOGICAL_FRAGMENT:
                    nb_incomplete_words += 1

        return nb_incomplete_words

    # TODO: implementer Communicators dans NSE (interjection est maintenant communicator)
    @staticmethod
    def _count_interjections(data, config):
        nb_interjections = 0
        interjections_list = utils.get_list_items(config, 'interjections.cfg')

        for ut in data.utterances:
            for t in ut.tokens:
                # Calculates interjections as per CHAT format
                if t.token_type == nse.WordType.INTERJECTION:
                    nb_interjections += 1
                elif t.text in interjections_list:
                    nb_interjections += 1

        return nb_interjections

class Lexicon(MeasureInterface, ABC):
    #TODO: Ajouter une mesure du ratio
    def calculate(self, data, config: {}) -> {}:
        #count synonyms
        closed_class_words = data.count_closed_class_words()  #NSE's pos tag
        #MLU : in the session in morphemes. (Tokens that have a part of speech tag)
        #Revisions, fillers, and unintelligible utterances excluded.
        mean_length_utterance = data.mean_length_of_utterance()
        nouns = data.count_nouns()
        open_class_words = data.count_open_class_words() #NSE's pos tag
        pronouns = data.count_pronouns()
        #count of utterance terminators in the session. Ex : +..., +..?, +!? etc.
        terminator_count = data.count_utterance_terminators()
        word_count = data.count_words() #word tokens only
        words_per_minute = data.words_per_minute()

        return {'closed_class_words': closed_class_words,'mean_length_utterance': mean_length_utterance, 'nouns': nouns,
                'open_class_words': open_class_words,'pronouns': pronouns,  'terminator_count': terminator_count,
                'word_count': word_count, 'words_per_minute': words_per_minute}


'''
#TODO: Integrees dans #24
    @staticmethod
    def _calculate_hapax(self):
        hapax_legomena = 0
        hapax_dislegomena = 0
        lemmas_counts = Counter(lemmas)
        for (lemma, count) in lemmas_counts.items():
            ## HAPAX LEGOMENA : Number of lemmas mentioned only once
            if count == 1:
                hapax_legomena += 1
                ## HAPAX DISLEGOMENA : Number of lemmas mentioned exactly twice
            if count == 2:
                hapax_dislegomena += 1

    @staticmethod
    def _calculate_brunet_index(word_count):
        from collections import Counter
        lemmas_counts = Counter(lemmas)
        vocab_size = len(lemmas_counts)

        brunet_index = 0
        if word_count > 0 and vocab_size > 0:
            brunet_index = word_count ** vocab_size ** (-0.172)

    @staticmethod
    def _calculate_honore_r(word_count):
        honore_r_statistics = 0
        if word_count > 0 and vocab_size > 0 and (1 - (hapax_legomena / vocab_size) > 0):
            honore_r_statistics = (100 * math.log(word_count)) / (1 - (hapax_legomena / vocab_size))


    @staticmethod
    def _calculate_ttr():
        if vocab_size > 0:
            ttr = hapax_legomena / vocab_size

    @staticmethod
    def _calculate_yule():
        words_count = Counter(words)
        n = sum(words_count.values())
        n2 = sum([i ** 2 for i in words_count.values()])
        if n > 0:
            yule_k = 10000 * ((n2 - n) / (n ** 2)) - (1 / n)

    @staticmethod
    def _calculate_sichel_s():
        if vocab_size > 0:
            sichel_s = hapax_dislegomena / vocab_size

    @staticmethod
    def _calculate_entropy(words):
        words_count = Counter(words)
        if words> 0:
            entropy = -sum(count / words * math.log(count / words, 2) for count in 
'''