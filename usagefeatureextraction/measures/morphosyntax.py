from collections import Counter

from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
from usagefeatureextraction.dynexec.Orchestrator import UfeExceptions
from usagefeatureextraction import utils


class Distribution(MeasureInterface):
    def calculate(self, session, config: {}) -> {}:
        try:
            upos_measures = Distribution._calculate_pos_distribution(session)
            return upos_measures
        except Exception as e:
            raise UfeExceptions(str(e), "Distribution", "b257")

    @staticmethod
    def _calculate_pos_distribution(session) -> {}:
        """
        Calculates the frequencies of pos tags and their ratios. Creates two dictionaries and appends a suffix
        according to the measure.

        :param session: Session object containing the pos tags.
        :returns: Dictionary of pos frequencies and pos ratios.
        """
        upos_freq = Counter(str(vt.pos) + "_freq" for utterance in session.utterances for vt in utterance.verbatim_tokens)
        number_words = session.count_words()
        ratios = {k[:-5] + "_ratio": round(v / number_words, 3) for (k, v) in upos_freq.items()}

        return upos_freq | ratios


class SyntacticDictionary:
    """
    This class instantiates a dictionary representing the syntactic tree. It contains a counter, which shows the number
    of the different phrases in the tree.
    """

    def __init__(self, session):
        self.dictionary = self._make_syntactic_dict(session)
        self.counter = {}
        self.counter = self._get_key_count(self.dictionary, self.counter)

    @staticmethod
    def _make_syntactic_dict(session) -> {}:
        phrases_dict = {"Root": {'count': 0}}
        trace = ['Root']

        for utt in session.utterances:
            root = utt.constituents
            phrases_dict['Root']['count'] += 1
            for child in root.children:
                if child.label in utils.CLAUSE_LABELS:
                    trace.append(child.label)
                    if child.label in phrases_dict['Root']:
                        phrases_dict['Root'][child.label]['count'] += 1
                    else:
                        phrases_dict['Root'].update({child.label: {"count": 1}})

                    if child.children:
                        phrases_dict, trace = SyntacticDictionary._build_syntactic_dictionary(phrases_dict,
                                                                                              child.children, trace)

        return phrases_dict

    @staticmethod
    def _build_syntactic_dictionary(phrases_dict, children, trace) -> tuple:
        """
        Recursive function that iterates through a tree (tuple) to create a nested dictionary of phrases and their count
        The function uses utils.CLAUSE_LABELS, a list of all Penn Treebank tags that represent phrases.

        :param phrases_dict: Dictionary that's being built
        :param children: Node of the tree to iterate through
        :trace: List of keys that indicate where we are in the dictionary
        :returns: A dictionary of phrases and their counts
        """
        punctuation = ".,!?:'"
        for n in children:
            # Dynamically access a subdictionary based on recursion level
            access_path = "phrases_dict" + "".join(f"[{repr(key)}]" for key in trace)
            temp_dict = eval(access_path)
            if n.label in utils.CLAUSE_LABELS:
                temp_dict.setdefault(n.label, {"count": 0})["count"] += 1
                trace.append(n.label)

                if n.children and len(n.children) > 1:
                    phrases_dict, trace = SyntacticDictionary._build_syntactic_dictionary(phrases_dict, n.children,
                                                                                          trace)
                else:
                    # Add the number of words in the tree leaves at the last level of the iteration.
                    if n.label not in punctuation:
                        temp_dict[n.label]['nb_words'] = temp_dict[n.label].get('nb_words', 0) + 1
                    trace = trace[:-1]
            # We've reached a tree leaf. Count the number of words.
            elif n.label not in punctuation:
                temp_dict['nb_words'] = temp_dict.get('nb_words', 0) + 1

        trace = trace[:-1]
        return phrases_dict, trace

    @staticmethod
    def _get_key_count(d, counter) -> {}:
        """
        Returns the total count for each key in the dictionary, regardless of the dict level.
       :param d: Dictionary that has a key and its count
        """
        for key, value in d.items():
            if isinstance(value, dict):
                counter.setdefault(key, {"nb_items": 0})['nb_items'] += value['count']
                counter[key]['nb_words'] = counter[key].get('nb_words', 0) + value.get('nb_words', 0)
                counter = SyntacticDictionary._get_key_count(value, counter)
        return counter


class SyntacticComplexity(MeasureInterface):
    def calculate(self, session, config: {}) -> {}:
        syntactic_dict = SyntacticDictionary(session)
        word_count = session.count_words()
        mean_syntactic_density = SyntacticComplexity._calculate_mean_syntactic_density(syntactic_dict.counter)
        phrase_type_ratios = SyntacticComplexity._calculate_phrase_type_ratios(syntactic_dict.counter, word_count)
        measures = {**mean_syntactic_density, **phrase_type_ratios}

        return measures

    @staticmethod
    def _calculate_mean_syntactic_density(counter) -> {}:
        """
        Calculates the mean word density of each phrase type.
        :returns: Mean density dictionary
        """
        mean_density = {}
        for k, v in counter.items():
            mean = round(v['nb_words'] / v['nb_items'], 3) if v['nb_items'] > 0 else 0
            mean_density.update({k: mean})

        return mean_density

    @staticmethod
    def _calculate_phrase_type_ratios(counter, word_count):
        """
        Calculates ratio of the number of different phrases
        :returns: Ratio density
        """
        phrase_ratio = {}
        for k, v in counter.items():
            ratio = round(v['nb_items'] / word_count, 3) if v['nb_items'] > 0 else 0
            phrase_ratio.update({k: ratio})

        return phrase_ratio
