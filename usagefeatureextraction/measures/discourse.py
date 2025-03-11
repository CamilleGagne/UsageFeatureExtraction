from abc import ABC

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
            "syllable_pauses": data.count_syllable_pauses(),
            "unfilled_pauses": data.count_unfilled_pauses(),
        }
        measures.update(Pauses._calculate_pause_types(data))

        return measures

    @staticmethod
    def _calculate_pause_types(data) -> {}:
        """
        total_time_duration_pause = durée totale des pauses ayant un timestamp et non un marqueur de pause.
        """
        # TODO: Add which type of clause the pause is in front of.
        pauses = {
            'SHORT_pauses': {'number': 0},
            'MEDIUM_pauses': {'number': 0},
            'LONG_pauses': {'number': 0},
            'total_time_duration_pauses': 0,
            'DURATION_pauses': {'number': 0},
            'total_pauses': {'number': 0}
        }

        for ut in data.utterances:
            for idx, t in enumerate(ut.tokens):
                if t.token_type.name == 'PAUSE':
                    pauses['total_pauses']['number'] += 1
                    pauses[t.pause_type.name + '_pauses']['number'] += 1
                    if t.pause_type.name == 'DURATION':
                        #Todo: test if this works with an example
                        pauses['total_time_duration_pauses'] += t.pause_type.value

                    next_item = ut.tokens[idx + 1].pos if ut.tokens[idx + 1].token_type.name == 'WORD' \
                        else ut.tokens[idx + 1].token_type.name

                    if pauses[t.pause_type.name + '_pauses'].get(next_item):
                        pauses[t.pause_type.name + '_pauses'][next_item] += 1
                    else:
                        pauses[t.pause_type.name + '_pauses'].update({next_item: 1})

                    #Indicated sentence starts with a pause. No need for end of sentence as that would be tailing off.
                    if idx == 0:
                        pauses[t.pause_type.name + '_pauses'].update({"Beg_of_sentence": 1})

        return pauses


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
