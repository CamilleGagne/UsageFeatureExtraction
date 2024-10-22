from abc import ABC
import os
import noisy_speech_eval as nse

import log_config
from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
from usagefeatureextraction import helper

logger = log_config.setup_logger()


class Pauses(MeasureInterface, ABC):

    def calculate(self, data, config: {}) -> {}:
        filled_pauses = data.count_filled_pauses()
        pause_types = Pauses._calculate_pause_types(data)
        unfilled_pauses = data.count_unfilled_pauses()

        return {"filled_pauses": filled_pauses,"long_pauses": pause_types['long_pauses'],
                "medium_pauses": pause_types['medium_pauses'], "short_pauses": pause_types['short_pauses'],
                'total_pauses': pause_types['total_pauses'], "unfilled_pauses": unfilled_pauses, }

    @staticmethod
    #TODO: handle other pauses which have (...+)
    def _calculate_pause_types(data):
        pause_types = {
            "short_pauses": 0,
            "medium_pauses": 0,
            "long_pauses": 0,
            "total_pauses": 0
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

        return pause_types


#TODO: en chat, les expressions sont &=, mais presentement l'info n'est pas conservee par nse
class Expressions(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        nb_expressions = 0
        expressions_list = helper.get_item_list(config, 'expressions.cfg')

        for ut in data.utterances:
            for t in ut.tokens:
                if t.text in expressions_list:
                    nb_expressions += 1

        return {"number_expressions": nb_expressions}

