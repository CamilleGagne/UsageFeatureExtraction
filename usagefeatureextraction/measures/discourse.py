from abc import ABC
from collections import Counter, defaultdict

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
from usagefeatureextraction.dynexec.Orchestrator import UfeExceptions
from .. import utils


class Expressions(MeasureInterface, ABC):
    """
    Les expressions indiquent des sons non-linguistiques tels que tousser, rire ou bailler.
    Elles permettent aussi d'indiquer quand une personne crie ou chuchote et englobent des
    onomatopées comme 'urh' et huh'.
    """

    def calculate(self, data, config: {}) -> {}:
        try:
            measures = {"nb_expressions": 0}
            expressions_list = utils.get_list_items(config, 'expressions.json')

            for ut in data.utterances:
                for t in ut.tokens:
                    if t.text in expressions_list:
                        measures["nb_expressions"] += 1

            return measures
        except Exception as e:
            raise UfeExceptions(str(e), "Expressions", "9232")


class Pauses(MeasureInterface, ABC):

    def calculate(self, data, config: {}) -> {}:
        """
        Filler words are onomatopoeias such as "um", "uh", "er", etc.
        """
        try:
            measures = {
                "filled_pauses": data.count_filled_pauses(),
                "syllable_pauses": data.count_syllable_pauses(),
                "unfilled_pauses": data.count_unfilled_pauses(),
            }
            measures.update(Pauses._calculate_pause_types(data))
            return measures
        except Exception as e:
            raise UfeExceptions(str(e), "Pauses", "f8e2")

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
                        pauses[t.pause_type.name + '_pauses'][str(next_item)] += 1
                    else:
                        pauses[t.pause_type.name + '_pauses'].update({str(next_item): 1})

                    #Indicated sentence starts with a pause. No need for end of sentence as that would be tailing off.
                    if idx == 0:
                        pauses[t.pause_type.name + '_pauses'].update({"Beg_of_sentence": 1})

        return pauses


class ReferenceChain(MeasureInterface, ABC):
    def __init__(self, data):
        self.data = data
        self.coref_list = ReferenceChain._extract_coref_chains(data)
        self.grouped_corefs = defaultdict(list)

        for c in self.coref_list:
            if c['pos'] != 'DET':
                self.grouped_corefs[c['index']].append(c)

    def calculate(self, data, config: {}) -> {}:
        try:
            coreference = ReferenceChain(data)
            anaphoras, cataphoras = coreference._calculate_endophoras()

            measures = {
                "nb_missing_referent": coreference._calculate_missing_referent(),
                "nb_anaphoras": anaphoras,
                "nb_cataphoras": cataphoras,
                "mean_coref_length": coreference._calculate_coref_mean_length(),
                "coref_ratio": coreference._calculate_coreference_ratio(),
                "coref_chain_count": coreference._calculate_chain_count(),
                "coref_density": coreference._calculate_coreference_density(),
                "coref_mean_distance": coreference._calculate_coreference_mean_distance()
            }
            return measures
        except Exception as e:
            raise e if isinstance(e, UfeExceptions) else UfeExceptions(str(e), "Reference Chain", "714a")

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
            for token_idx, v_token in enumerate(utt.verbatim_tokens):
                if hasattr(v_token, "coref_chains") and v_token.coref_chains:
                    for c in v_token.coref_chains:
                        coref = c.to_json()
                        coref['word'] = v_token.text
                        coref['pos'] = v_token.pos
                        coref['token_idx'] = token_idx
                        coref['utterance_idx'] = utt_idx
                        coref_list.append(coref)

        return coref_list

    def _calculate_missing_referent(self) -> int:
        """
        Calculates the number of pronouns that do not have any referent.
        :param corefs: List of coreference chains objects from Stanza.
        :returns: Number of pronouns without antecedent.
        """
        nb_coref = 0
        # List of coreferences appearing only once, meaning they don't have an antecedent.
        idx_freq = Counter(c['index'] for c in self.coref_list)
        single_coref = [c for c in self.coref_list if idx_freq[c['index']] == 1]

        # Check if word is a pronoun. It's expected that nouns may appear as having no antecedent, so we don't want to
        # count them. e.g: "They want cookies", cookies will show up as having no antecedent, which is not an error.
        for coref in single_coref:
            if coref.get('pos') == 'PRON':
                nb_coref += 1

        return nb_coref

    def _calculate_endophoras(self) -> tuple[int, int]:
        """
        Calculates the number of pronouns which have a referent before (anaphoras) and after (cataphoras).

        :param corefs: List of coreference chains objects.
        :returns: Number of anaphoras and number of cataphoras.
        """
        nb_anaphoras = nb_cataphoras = 0

        for group in self.grouped_corefs.values():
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

        return nb_anaphoras, nb_cataphoras

    def _calculate_coref_mean_length(self) -> float:
        """
        Calculates the mean length of coreference chains.
        :returns: Mean length of coreference chains.
        """
        coref_dict = {}
        for k, v in self.grouped_corefs.items():
            coref_dict.update({k: len([i['utterance_idx'] for i in v if i['pos'] != 'DET'])})

        return sum(coref_dict.values()) / len(coref_dict) if len(coref_dict) > 0 else 0.0

    def _calculate_coreference_ratio(self) -> float:
        """
        Calculates the ratio of coreference chain per sentence.
        """

        dict_by_utt = defaultdict(set)
        for coref in self.coref_list:
            dict_by_utt[coref["utterance_idx"]].add(coref["index"])

        result = {k: len(v) for k, v in dict_by_utt.items()}

        return sum(result.values()) / len(result) if len(result) > 0 else 0.0

    def _calculate_chain_count(self) -> {}:
        """
        Calculates the number of chain of each length.
        """
        chain_count = {}
        for k, v in self.grouped_corefs.items():
            key_name = "coref_length_" + str(len(v))
            chain_count[key_name] = chain_count.get(key_name, 0) + 1

        return chain_count

    def _calculate_coreference_density(self):
        """
        Calculates the proportion of words that are part of a coreference chain.
        """
        nb_words = self.data.count_words()

        return round(len(self.coref_list) / nb_words, 3)

    def _calculate_coreference_mean_distance(self) -> float:
        """
        Calculates the mean distance between a referent and its coreferences.
        """
        length = nb_coref = 0
        for item in self.grouped_corefs.values():
            nb_coref += len(item)
            for idx in reversed(range(1, len(item))):
                length += item[idx]['token_idx'] - item[idx - 1]['token_idx']
        return round(length / nb_coref, 3) if nb_coref > 0 else 0.0


class Speech(MeasureInterface, ABC):
    def calculate(self, data, config: {}) -> {}:
        try:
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
        except Exception as e:
            raise UfeExceptions(str(e), "Speech", "82d7")
