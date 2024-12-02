from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
from collections import Counter
'''
Legacy: UsAge avait une fonction pour "remove "looks like" form found in transcriptions as it is not wanted in the context of the
        Cookie Theft Picture description task.". 
'''


'''
Fonctions disponibles dans NSE, basee sur le %mor tier et le tagging de NSE:
data.count_bound_morphemes
data.count_free_morphemes
'''

class Postagging(MeasureInterface):
    def calculate(self, document, config: {}) -> {}:
        adjusted_document = Postagging._adjust_pos_tags(document, config)
        upos_freq, upos_ratio = Postagging._calculate_pos_distribution(adjusted_document)
        return {'upos_freq': dict(upos_freq), 'upos_ratio': dict(upos_ratio)}

    @staticmethod
    def _calculate_pos_distribution(document):
        upos_freq = Counter(word.upos for sentence in document.sentences for word in sentence.words)
        ratios = {k: round(v / document.num_words, 3) for (k, v) in upos_freq.items()}

        return upos_freq, ratios





