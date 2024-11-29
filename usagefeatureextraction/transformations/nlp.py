import re
from stanza import Pipeline, Document
import log_config
from usagefeatureextraction.dynexec.TransformationInterface import TransformationInterface

logger = log_config.setup_logger()


class NaturalLanguageProcessing(TransformationInterface):

    def execute(self, data, config: {}) -> Document:
        try:
            lang = config["lang"] if config else 'en'
            nlp = Pipeline(lang=lang)
            # Get string of verbatim tokens and remove pauses
            text = " ".join(ut.verbatim_string() for ut in data.utterances)
            text = re.sub(r"\(\.+\)", "", text)

            doc = nlp(text)
            doc.lang = lang
            return doc
        except Exception as e:
            logger.error("Error while doing POS tagging: ", e)
