from noisy_speech_eval import Session

from usagefeatureextraction.dynexec.TransformationInterface import TransformationInterface
from usagefeatureextraction.dynexec.Orchestrator import UfeExceptions
from .. import utils, log_config

logger = log_config.setup_logger()


class NlpProcessing(TransformationInterface):

    def execute(self, data, config: dict, pipeline=None) -> Session:

        try:
            doc = utils.get_stanza_document(pipeline, data, config)

            # Merge info form tagger in session object
            for utt, sentence in zip(data.utterances, doc.sentences):
                if 'constituency' in pipeline:
                    utt.constituents = sentence.constituency
                for v_token, word in zip(utt.verbatim_tokens, sentence.words):
                    if v_token.text == word.text:
                        v_token.pos = word.pos
                        if 'coref' in pipeline:
                            v_token.coref_chains = word.coref_chains
                        if 'depparse' in pipeline:
                            v_token.syntactic_head = word.head
                            v_token.deprel = word.deprel

            if config.get("postagging_corrections"):
                return NlpProcessing._adjust_pos_tags(data, config)
            return data
        except Exception as e:
            raise e if isinstance(e, UfeExceptions) else UfeExceptions(str(e), "POS tagging", "272a")

    @staticmethod
    def _adjust_pos_tags(data, config) -> Session:
        if config and config['lang'] == 'en':

            for utt in data.utterances:
                for idx, word in enumerate(utt.verbatim_tokens):
                    # They're walking that way --> 're devrait etre une auxiliaire
                    if word.text == "re" and word.pos != "AUX":
                        word.pos = "AUX"

                    # Erreur de present progressif: ex: The woman's walking home. Le tagger identifie 's comme
                    # le possessif et 'walking' comme un nom
                    if word.pos == 'NOUN' and word.text.endswith("ing") and utt.verbatim_tokens[idx - 1].text == "s":
                        if utt.verbatim_tokens[idx + 1].pos != "VERB":
                            word.pos = "VERB"
                            utt.verbatim_tokens[idx - 1].pos = 'AUX'

                # We don't incorporate the word "throat", because in DementiaBank
                # it is a mark of participants clearing their throats
                utt.tokens = [word for word in utt.tokens if word.text != 'throat']

        return data


