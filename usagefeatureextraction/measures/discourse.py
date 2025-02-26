from abc import ABC
from collections import Counter, defaultdict
import noisy_speech_eval as nse

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
import usagefeatureextraction.utils as utils


class Reflexiveness(MeasureInterface):
    def calculate(self, data, config: {}) -> {}:
        coref_list = self._extract_coref_chains(data)
        anaphoras, cataphoras = self._calculate_endophoras(coref_list)

        measures = {
            "nb_empty_coref": self._calculate_empty_coref(coref_list),
            "nb_anaphoras": anaphoras,
            "nb_cataphoras": cataphoras
        }

        return measures

    @staticmethod
    def _extract_coref_chains(data) -> []:
        """
        We get the coreferents from the tagger at the word level. It's inconvenient to access and manipulate,
        so we create a list of all coref_chains objects as json and append the index of the word and sentence it belongs to.
       :param data: Session object containing coreferences from Stanza.
       :return: List of coreference chains with token id
        """
        coref_list = []
        for utt_idx, utt in enumerate(data.utterances):
            for token_idx, token in enumerate(utt.tokens):
                for c in token.coref_chains:
                    coref = c.to_json()
                    coref['word'] = token.text
                    coref['pos'] = token.pos
                    coref['token_idx'] = token_idx
                    coref['utterance_idx'] = utt_idx
                    coref_list.append(coref)

        return coref_list

    @staticmethod
    def _calculate_empty_coref(corefs) -> int:
        """
        Calculates the number of pronouns that do not have any referent.
        :param corefs: List of coreference chains objects from Stanza.
        :returns: Number of pronouns without antecedent.
        """
        nb_coref = 0
        # List of coreferences appearing only once, meaning they don't have an antecedent.
        idx_freq = Counter(c['index'] for c in corefs)
        single_coref = [c for c in corefs if idx_freq[c['index']] == 1]

        # Check if word is a pronoun. It's expected that nouns may appear as having no antecedent, so we don't want to
        # count them. e.g: "They want cookies", cookies will show up as having no antecedent, which is not an error.
        for coref in single_coref:
            if coref.get('pos') == 'PRON':
                nb_coref += 1

        return nb_coref

    @staticmethod
    def _calculate_endophoras(corefs) -> tuple[int, int]:
        """
        Calculates the number of pronouns which have a referent before (anaphoras) and after (cataphoras).

        :param corefs: List of coreference chains objects.
        :returns: Number of anaphoras and number of cataphoras.
        """
        nb_anaphoras = nb_cataphoras = 0

        grouped_corefs = defaultdict(list)
        for c in corefs:
            grouped_corefs[c['index']].append(c)

        for group in grouped_corefs.values():
            # Find index of referent. For example, index 1 in the sequence 'The woman, she...' because woman is the referent.
            ref_idx = next((i for i, g in enumerate(group) if g.get("is_representative") and g.get("pos") != "DET"),
                           None)

            if ref_idx is not None:
                for idx, item in enumerate(group):
                    if item.get('pos') == 'PRON':
                        if idx < ref_idx:
                            nb_cataphoras += 1
                        elif idx > ref_idx:
                            nb_anaphoras += 1
            else:
                raise Exception

        return nb_anaphoras, nb_cataphoras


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
