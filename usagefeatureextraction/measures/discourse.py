from abc import ABC
import noisy_speech_eval as nse

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
import usagefeatureextraction.utils as utils

dataframe_category = "discourse"

#TODO: en chat, les expressions sont &=, mais presentement l'info n'est pas conservee par nse
#Les expressions indiquent des sons non-linguistiques tels que tousser, rire ou bailler. Elles permettent
# aussi d'indiquer quand une personne crie ou chuchote et englobent des onomatopées comme 'urh' et huh'.
class Expressions(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        dictionary = {"nb_expressions" : 0}
        expressions_list = utils.get_list_items(config, 'expressions.cfg')

        for ut in data.utterances:
            for t in ut.tokens:
                if t.text in expressions_list:
                    dictionary["nb_expressions"] += 1

        return utils.create_df_from_dict(dictionary, dataframe_category)


class Pauses(MeasureInterface, ABC):

    def calculate(self, data, config: {}) -> {}:
        #ie: filler words like "um", "uh", "er", etc.
        dictionary= {
            "filled_pauses" : data.count_filled_pauses(),
            "pause_types" : Pauses._calculate_pause_types(data),
            "syllable_pauses" : data.count_syllable_pauses(),
            "unfilled_pauses" : data.count_unfilled_pauses(),
        }

        return utils.create_df_from_dict(dictionary, dataframe_category)

    #total_time_duration_pause = durée totale des pauses ayant un timestamp et non un marqueur
    #total_duration_time = nombre total de pauses ayant un timestamp et non un marqueur
    @staticmethod
    def _calculate_pause_types(data):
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

        dictionary = {
            "duration" : data.duration(),
            "empty_speech" : data.count_empty_speech(),
            "false_start" : data.count_false_starts(),
            "jargon" : data.count_jargon(),
            "overlaps" : data.count_overlaps(),
            "unintelligible_sequence" : data.count_unintelligible_sequences()
        }

        return utils.create_df_from_dict(dictionary, dataframe_category)
