from abc import ABC

import log_config
from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
from usagefeatureextraction.srcreader.chareader import ChaData

logger = log_config.setup_logger()
'''
duration         
mean_length_of_utterance
count_utterance_terminators
count_abandoned_utterances
count_empty_speech
count_neologisms
count_jargon
count_bound_morphemes
count_free_morphemes
count_pronouns
count_nouns
count_agrammatic_utterances
count_retraced_sequences
count_false_starts
count_unintelligible_sequences
'''


class Taille(MeasureInterface, ABC):

    @classmethod
    def calculate(cls, data, config: {}) -> {}:
        """
        Mesure bullshit pour prototyper

        :param text:
        :param config:
        :return:
        """
        text = data.text if isinstance(data, ChaData) else data
        return {"taille": len(text.split())}


class Words(MeasureInterface, ABC):

    @classmethod
    def calculate(cls, data, config: {}) -> {}:
        if isinstance(data, ChaData):
            word_measures = cls.calculate_chat_words(data.chat)
        elif isinstance(data, str):
            word_measures = cls.calculate_text_words(data)
        else:
            logger.error('Unhandled file format (32c8d28a)')
            raise ValueError('File type not handled')

        return word_measures

    @classmethod
    def calculate_chat_words(cls, data) -> {}:
        word_count = data.count_words()
        words_per_minute = data.words_per_minute()
        closed_class_words = data.count_closed_class_words()
        open_class_words = data.count_open_class_words()
        return {"word_count": word_count, "words_per_minute": words_per_minute,
                "closed_class_words": closed_class_words, "open_class_words": open_class_words}

    @classmethod
    def calculate_text_words(cls, data: str) -> {}:
        # TODO: Implementer les memes mesures pour le format text
        return {}


class Pauses(MeasureInterface, ABC):

    @classmethod
    def calculate(cls, data, config: {}) -> {}:
        if isinstance(data, ChaData):
            pause_measures = cls.calculate_chat_pauses(data.chat)
        elif isinstance(data, str):
            pause_measures = cls.calculate_text_pauses(data)
        else:
            logger.error('Unhandled file format (1dd8103c)')
            raise ValueError('File type not handled')

        return pause_measures

    @classmethod
    def calculate_chat_pauses(cls, data: ChaData) -> {}:
        try:
            unfilled_pauses = data.count_unfilled_pauses()
            filled_pauses = data.count_filled_pauses()
        except Exception as e:
            print(e)

        return {"unfilled_pauses": unfilled_pauses, "filled_pauses": filled_pauses}

    @classmethod
    def calculate_text_pauses(cls, data: str) -> {}:
        # TODO: Implementer les memes calculs pour le format text
        return {}


class Errors(MeasureInterface, ABC):

    @classmethod
    def calculate(cls, data, config: {}) -> {}:
        if isinstance(data, ChaData):
            error_measures = cls.calculate_chat_errors(data.chat)
        elif isinstance(data, str):
            error_measures = cls.calculate_text_errors(data)
        else:
            logger.error('Unhandled file format (1d3144fe)')
            raise ValueError('File type not handled')

        return error_measures

    @classmethod
    def calculate_chat_errors(cls, data: ChaData) -> {}:
        semantic_errors = data.count_semantic_errors()
        phonological_errors = data.count_phonological_errors()

        return {"semantic_errors": semantic_errors, "phonological_errors": phonological_errors}

    @classmethod
    def calculate_text_errors(cls, data: str) -> {}:
        # TODO: Implementer les memes mesures pour le format text
        return {}
