from abc import ABC
import noisy_speech_eval as nse

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
import usagefeatureextraction.utils as utils


class Expressions(MeasureInterface, ABC):
    """
    Les expressions indiquent des sons non-linguistiques tels que tousser, rire ou bailler.
    Elles permettent aussi d'indiquer quand une personne crie ou chuchote et englobent des
    onomatopées comme 'urh' et huh'.
    """

    def calculate(self, data, config: {}) -> {}:
        measures = {"nb_expressions": 0}
        expressions_list = utils.get_list_items(config, 'expressions.json')

        for ut in data.utterances:
            for t in ut.tokens:
                if t.text in expressions_list:
                    measures["nb_expressions"] += 1

        return measures


class Pauses(MeasureInterface, ABC):

    def calculate(self, data, config: {}) -> {}:
        """
        Filler words are onomatopoeias such as "um", "uh", "er", etc.
        """
        measures = {
            "filled_pauses": data.count_filled_pauses(),
            "pause_types": Pauses._calculate_pause_types(data),
            "syllable_pauses": data.count_syllable_pauses(),
            "unfilled_pauses": data.count_unfilled_pauses(),
        }

        return measures

    @staticmethod
    def _calculate_pause_types(data) -> {}:
        """
        total_time_duration_pause = durée totale des pauses ayant un timestamp et non un marqueur de pause.
        total_duration_time = nombre total de pauses ayant un timestamp et non un marqueur de pause.
        """
        pause_types = {
            'short_pauses': 0,
            'medium_pauses': 0,
            'long_pauses': 0,
            'total_time_duration_pauses': 0,
            'total_duration_pauses': 0,
            'total_pauses': 0
        }

        for ut in data.utterances:
            for t in ut.tokens:
                if t.token_type == nse.TokenType.PAUSE:
                    pause_types['total_pauses'] += 1
                    if t.pause_type == nse.PauseType.SHORT:
                        pause_types['short_pauses'] += 1
                    elif t.pause_type == nse.PauseType.MEDIUM:
                        pause_types['medium_pauses'] += 1
                    elif t.pause_type == nse.PauseType.LONG:
                        pause_types['long_pauses'] += 1
                    elif t.pause_type == nse.PauseType.DURATION:
                        pause_types['total_time_duration_pauses'] += 1
                        pause_types['total_duration_pauses'] += t.duration

        return pause_types


class Speech(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        measures = {
            "duration": data.duration(),
            "empty_speech": data.count_empty_speech(),
            "false_start": data.count_false_starts(),
            "jargon": data.count_jargon(),
            "mean_length_utterance": data.mean_length_of_utterance(),
            "overlaps": data.count_overlaps(),
            "unintelligible_sequence": data.count_unintelligible_sequences(),
            "words_per_minute": data.words_per_minute()
        }

        return measures
