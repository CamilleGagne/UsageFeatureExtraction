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
        total_words = document.num_words
        upos_freq = Counter(word.upos for sentence in document.sentences for word in sentence.words)
        ratios = {k: round(v / total_words, 3) for (k, v) in upos_freq.items()}

        return upos_freq, ratios

    @staticmethod
    def _adjust_pos_tags(document, config):
        if config['lang'] == 'en':
            adjustment_count = 0      #Not used anymore, but may be useful?

            for sentence in document.sentences:
                for idx, word in enumerate(sentence.words):
                    # They're walking that way --> 're devrait etre une auxiliaire
                    if word.text == "'re" and word.upos is not "AUX":
                        word.upos = "AUX"
                        word.lemma = "be"
                        adjustment_count += 1

                    # Erreur de present progressif: ex: The woman's walking home. Le tagger identifie 's comme le possessif et 'walking' comme un nom
                    if word.upos == 'NOUN' and word.text.endswith("ing") and sentence.words[idx - 1].text == "'s":
                        if sentence.words[idx + 1].upos != "VERB":
                            word.upos = "VERB"
                            word.lemma = word.text[:-3]
                            word.feats = 'Tense=Pres|VerbForm=Part'
                            # TODO: reacalculate head and deprel
                            word.deprel = None
                            word.head = None
                            sentence.words[idx - 1].upos = 'AUX'
                            sentence.words[idx - 1].lemma = 'be'
                            sentence.words[idx - 1].deprel = None
                            sentence.words[idx - 1].head = None
                            sentence.words[idx - 1].feats = 'Mood=Ind|Number=Sing|Person=3|Tense=Pres|VerbForm=Fin'
                            adjustment_count += 2

                    # TODO: Make sure we are using DementiaBank
                    # Should this be fragment?
                    # We don't incorporate the word "throat", because in DementiaBank
                    # it is a mark of participants clearing their throats
                    if word.text == 'throat':
                        #remove word throat from sentence
                        sentence.text = sentence.text.replace("throat", '')
                        del sentence.words[idx]

        return document



