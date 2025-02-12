from noisy_speech_eval import Session
from stanza import Pipeline

from usagefeatureextraction.dynexec.TransformationInterface import TransformationInterface
from usagefeatureextraction import utils
import log_config

logger = log_config.setup_logger()


class Postagging(TransformationInterface):

    def execute(self, data, config: {}) -> Session:
        try:
            lang = config["lang"] if config else 'en'
            text = utils.extract_sentences_from_session(data)

            nlp = Pipeline(lang=lang, processors='tokenize,pos', tokenize_pretokenized=True, download_method=None)
            doc = nlp(text)

            # Merge info form tagger in session object
            for utt, sentence in zip(data.utterances, doc.sentences):
                for token, word in zip(utt.tokens, sentence.words):
                    if token.text == word.text:
                        token.pos = word.pos

            if config.get("postagging_corrections"):
                return Postagging._adjust_pos_tags(data, config)
            return data
        except Exception as e:
            logger.error('Error while doing POS tagging: ', e, '(898a40e0)')
            raise Exception('Error while doing POS tagging (898a40e0)')

    @staticmethod
    def _adjust_pos_tags(data, config) -> Session:
        if config and config['lang'] == 'en':

            for utt in data.utterances:
                for idx, word in enumerate(utt.verbatim_tokens):
                    # They're walking that way --> 're devrait etre une auxiliaire
                    if word.text == "re" and word.pos is not "AUX":
                        word.pos = "AUX"

                    # Erreur de present progressif: ex: The woman's walking home. Le tagger identifie 's comme
                    # le possessif et 'walking' comme un nom
                    if word.pos == 'NOUN' and word.text.endswith("ing") and utt.verbatim_tokens[idx - 1].text == "s":
                        if utt.verbatim_tokens[idx + 1].pos != "VERB":
                            word.pos = "VERB"
                            utt.verbatim_tokens[idx - 1].pos = 'AUX'

                    # We don't incorporate the word "throat", because in DementiaBank
                    # it is a mark of participants clearing their throats
                    utt.tokens = [word for word in utt.tokens for utt in data.utterances if word.text != 'throat']

        return data


'''
Not needed for now
class Dependencies(TransformationInterface):

    def execute(self, data, config: {}, correction=True) -> Document:
        try:
            lang = config["lang"] if config else 'en'
            nlp = Pipeline(lang=lang, processors='tokenize,mwt,pos,lemma,depparse', download_method=None)
            text = utils.extract_text_from_session_objects(data)

            doc = nlp(text)
            doc.lang = lang
            return doc
        except Exception as e:
            logger.error('Error while doing dependency parsing', e, '(de68082a)')
            raise Exception('Error while doing dependency parsing (de68082a)')
'''

class Coreferences(TransformationInterface):
    def execute(self, data, config: {}, correction=True) -> Document:
        try:
            lang = config["lang"] if config else 'en'
            nlp = Pipeline("en", processors="tokenize,pos,coref", download_method=None)
            text = utils.extract_text_from_session_objects(data)

            doc = nlp(text)
            doc.lang = lang
            return doc
        except Exception as e:
            logger.error('Error while doing dependency parsing', e, '(de68082a)')
            raise Exception('Error while doing dependency parsing (de68082a)')
