import re, stanza

import log_config
from usagefeatureextraction.dynexec.TransformationInterface import TransformationInterface

logger = log_config.setup_logger()


class NaturalLanguageProcessing(TransformationInterface):

    def execute(self, data, config: {}) -> stanza.Document:
        try:
            lang = config["lang"] if config else 'en'
            nlp = stanza.Pipeline(lang, download_method=None)

            # Get string of verbatim tokens and remove pauses
            text = " ".join(ut.verbatim_string() for ut in data.utterances)
            text = re.sub(r"\(\.+\)", "", text)

            doc = nlp(text)
            return doc
        except Exception as e:
            logger.error("Error while doing POS tagging: ", e)
