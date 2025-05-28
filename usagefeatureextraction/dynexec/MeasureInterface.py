import abc
from enum import Enum


class MeasureInterface(metaclass=abc.ABCMeta):
    @classmethod
    def __subclasshook__(cls, subclass):
        return (hasattr(subclass, 'calculate') and
                callable(subclass.calculate) or
                NotImplemented)

    @abc.abstractmethod
    def calculate(self, text: str, config: {}) -> {}:
        """

        :param text:
        :param config:
        :return:
        """
        raise NotImplementedError


'''
In the below section, we create Enum classes for all the measures we have. This is to centralize the labels in one 
single place, which allows to extract all the names when using the library and automatically update the documentation. 
'''


class ExpressionNames(Enum):
    nb_expressions = "nb_expressions"


class PausesNames(Enum):
    filled_pauses = "filled_pauses"
    syllable_pauses = "syllable_pauses"
    unfilled_pauses = "unfilled_pauses"
    SHORT_pauses_nb = "SHORT_pauses_nb"
    MEDIUM_pauses_nb = "MEDIUM_pauses_nb"
    LONG_pauses_nb = "LONG_pauses_nb"
    total_time_duration_pauses = "total_time_duration_pauses"
    DURATION_pauses_nb = "DURATION_pauses_nb"
    total_pauses_nb = "total_pauses_nb"
    beg_of_sentence = "beg_of_sentence"


class ReferenceChainsNames(Enum):
    nb_missing_referent = "nb_missing_referent"
    nb_anaphoras = "nb_anaphoras"
    nb_cataphoras = "nb_cataphoras"
    mean_coref_length = "mean_coref_length"
    coref_ratio = "coref_ratio"
    coref_density = "coref_density"
    coref_mean_distance = "coref_mean_distance"
    coref_length_ = "coref_length_"


class SpeechNames(Enum):
    duration = "duration"
    empty_speech = "empty_speech"
    false_start = "false_start"
    jargon = "jargon"
    mean_length_utterance = "mean_length_utterance"
    overlaps = "overlaps"
    unintelligible_sequence = "unintelligible_sequence"
    words_per_minute = "words_per_minute"


class DisfluenciesNames(Enum):
    nb_repetitions = "nb_repetitions"
    nb_retracing = "nb_retracing"


class DiversityNames(Enum):
    brunet_index = "brunet_index"
    entropy = "entropy"
    hapax_legomena = "hapax_legomena"
    hapax_dislegomena = "hapax_dislegomena"
    honore_r = "honore_r"
    sichel_s = "sichel_s"
    ttr = "ttr"
    yule_k = "yule_k"


class ErrorsNames(Enum):
    agrammatic_utterances = "agrammatic_utterances"
    disfluency_errors = "disfluency_errors"
    generic_errors = "generic_errors"
    neologism = "neologism"
    phonological_errors = "phonological_errors"
    semantic_errors = "semantic_errors"
    morphological_errors = "morphological_errors"


class FragmentsNames(Enum):
    nb_incomplete_words = "nb_incomplete_words"
    nb_incomplete_sentences = "nb_incomplete_sentences"
    nb_interjections = "nb_interjections"


class LexiconNames(Enum):
    closed_class_words_ratio = "closed_class_words_ratio"
    nouns_ratio = "nouns_ratio"
    open_class_words_ratio = "open_class_words_ratio"
    pronouns_ratio = "pronouns_ratio"
    terminator_ratio = "terminator_ratio"
    word_count = "word_count"


class DistributionsNames(Enum):
    _freq = "_freq"
    _ratio = "_ratio"


class SyntacticcomplexityNames(Enum):
    mean_syntactic_density_ = "mean_syntactic_density_"
    _syntactic_ratio = "_syntactic_ratio"
    flux_weight_ = "flux_weight_"
    mean_flux_weight = "mean_flux_weight"
    max_flux_weight = "max_flux_weight"


"""
Here we group all the Enum classes according to their parent measures, matching the filename and allowing users to
dynamically extract the names of the measures for each. 
"""

DiscourseNames = Enum("DiscourseNames", {**ExpressionNames.__members__, **PausesNames.__members__,
                       **ReferenceChainsNames.__members__,**SpeechNames.__members__})

LexicalNames = Enum("LexicalNames", {**DisfluenciesNames.__members__, **DiversityNames.__members__,
                                     **ErrorsNames.__members__, **FragmentsNames.__members__, **LexiconNames.__members__})

MorphosyntaxNames = Enum("MorphosyntaxNames", {**DistributionsNames.__members__, **SyntacticcomplexityNames.__members__})

AllMeasureNames = Enum("AllMeasureNames", {**DiscourseNames.__members__, **LexicalNames.__members__,
                                           **MorphosyntaxNames.__members__})