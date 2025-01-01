import re
import log_config

from stanza import Pipeline, Document
from usagefeatureextraction.dynexec.TransformationInterface import TransformationInterface

logger = log_config.setup_logger()


class Postagging(TransformationInterface):

    def execute(self, data, config: {}, correction=True) -> Document:
        try:
            lang = config["lang"] if config else 'en'
            nlp = Pipeline(lang=lang, processors='tokenize,pos', download_method=None)
            # Get string of verbatim tokens and remove pauses
            text = " ".join(ut.verbatim_string() for ut in data.utterances)
            text = re.sub(r"\(\.+\)", "", text)

            doc = nlp(text)
            doc.lang = lang
            if correction:
                return Postagging._adjust_pos_tags(doc, config)
            return doc
        except Exception as e:
            logger.error('Error while doing POS tagging: ', e, '(898a40e0)')
            raise Exception('Error while doing POS tagging (898a40e0)')

    @staticmethod
    def _adjust_pos_tags(document, config) -> Document:
        if config and config['lang'] == 'en':
            adjustment_count = 0  #Not used anymore, but may be useful?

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
                            # TODO: recalculate head and deprel
                            word.deprel = None
                            word.head = None
                            sentence.words[idx - 1].upos = 'AUX'
                            sentence.words[idx - 1].lemma = 'be'
                            sentence.words[idx - 1].deprel = None
                            sentence.words[idx - 1].head = None
                            sentence.words[idx - 1].feats = 'Mood=Ind|Number=Sing|Person=3|Tense=Pres|VerbForm=Fin'
                            adjustment_count += 2

                    # TODO: Ticket oepened in NSE
                    # We don't incorporate the word "throat", because in DementiaBank
                    # it is a mark of participants clearing their throats
                    if word.text == 'throat':
                        #remove word throat from sentence
                        sentence.text = sentence.text.replace("throat", '')
                        del sentence.words[idx]

        return document
