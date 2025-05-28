from abc import ABC
from collections import Counter, defaultdict

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface, DiscourseNames as dn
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
            measures = {dn.nb_expressions.name: 0}
            expressions_list = utils.get_list_items(config, 'expressions.json')

            for ut in data.utterances:
                for t in ut.tokens:
                    if t.text in expressions_list:
                        measures[dn.nb_expressions.name] += 1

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
                dn.filled_pauses.name: data.count_filled_pauses(),
                dn.syllable_pauses.name: data.count_syllable_pauses(),
                dn.unfilled_pauses.name: data.count_unfilled_pauses(),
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
            dn.SHORT_pauses_nb.name: 0,
            dn.MEDIUM_pauses_nb.name: 0,
            dn.LONG_pauses_nb.name: 0,
            dn.total_time_duration_pauses.name: 0,
            dn.DURATION_pauses_nb.name: 0,
            dn.total_pauses_nb.name: 0
        }

        for ut in data.utterances:
            for idx, t in enumerate(ut.tokens):
                if t.token_type.name == 'PAUSE':
                    pause_name = t.pause_type.name + '_pauses_'
                    pauses[dn.total_pauses_nb.name] += 1
                    pauses[pause_name + 'nb'] += 1
                    if t.pause_type.name == 'DURATION':
                        #Todo: test if this works with an example
                        pauses[dn.total_time_duration_pauses.name] += t.pause_type.value

                    next_item = ut.tokens[idx + 1].pos if ut.tokens[idx + 1].token_type.name == 'WORD' \
                        else ut.tokens[idx + 1].token_type.name

                    keyname = pause_name + dn.beg_of_sentence.name if idx == 0 else pause_name + str(next_item)

                    if pauses.get(keyname):
                        pauses[keyname] += 1
                    else:
                        pauses.update({keyname: 1})

        return pauses


class ReferenceChain(MeasureInterface, ABC):
    def __init__(self, data):
        self.data = data
        self.coref_list = ReferenceChain._extract_coref_chains(data)
        self.grouped_corefs = defaultdict(list)

        for c in self.coref_list:
            if c['pos'] != 'DET' and c['pos'] != 'ADJ' and c['pos'] != 'ADV':
                self.grouped_corefs[c['index']].append(c)

    def calculate(self, data, config: {}) -> {}:
        try:
            coreference = ReferenceChain(data)
            anaphoras, cataphoras = coreference._calculate_endophoras()

            measures = {
                dn.nb_missing_referent.name: coreference._calculate_missing_referent(),
                dn.nb_anaphoras.name: anaphoras,
                dn.nb_cataphoras.name: cataphoras,
                dn.mean_coref_length.name: coreference._calculate_coref_mean_length(),
                dn.coref_ratio.name: coreference._calculate_coreference_ratio(),
                dn.coref_density.name: coreference._calculate_coreference_density(),
                dn.coref_mean_distance.name: coreference._calculate_coreference_mean_distance()
            }
            measures.update(coreference._calculate_chain_count())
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

        return round(sum(coref_dict.values()) / len(coref_dict), 3) if len(coref_dict) > 0 else 0.0

    def _calculate_coreference_ratio(self) -> float:
        """
        Calculates the ratio of coreference chain per sentence.
        """

        dict_by_utt = defaultdict(set)
        for coref in self.coref_list:
            dict_by_utt[coref["utterance_idx"]].add(coref["index"])

        result = {k: len(v) for k, v in dict_by_utt.items()}

        return round(sum(result.values()) / len(result), 3) if len(result) > 0 else 0.0

    def _calculate_chain_count(self) -> {}:
        """
        Calculates the number of chain of each length.
        """
        chain_count = {}
        for k, v in self.grouped_corefs.items():
            key_name = dn.coref_length_.name + str(len(v))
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
                "mean_length_utterance": round(data.mean_length_of_utterance(), 3),
                "overlaps": data.count_overlaps(),
                "unintelligible_sequence": data.count_unintelligible_sequences(),
                "words_per_minute": round(data.words_per_minute(), 3)
            }

            return measures
        except Exception as e:
            raise UfeExceptions(str(e), "Speech - NSE", "82d7")
