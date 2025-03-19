from noisy_speech_eval.modules import chat_file_parser as cfp
import noisy_speech_eval as nse
import os
import re

from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface
from usagefeatureextraction.dynexec.Orchestrator import UfeExceptions
from .. import log_config
logger = log_config.setup_logger()


class TextReader(SourceReaderInterface):

    def read(self, path: str, config: {}) -> nse.Session:
        try:
            if not os.path.exists(path):
                logger.error(f"Could not find file {path} (3abe0708)")
                raise FileNotFoundError(f"Could not find file {path} (3abe0708)")

            with open(path, "r", encoding="UTF-8") as f:
                text_utterances = f.readlines()
            f.close()

            language = {config['lang']} if config['lang'] else {'en'}

            utterances, session_metadata = create_session_object(text_utterances, path)
            session = nse.Session(path[:-4], utterances, session_metadata, language)

            return session
        except Exception as e:
            raise e if isinstance(e, UfeExceptions) else UfeExceptions(str(e), "TEXT reader", "ae42")


def create_session_object(text, path) -> tuple:
    try:
        session_metadata = {'participants': [], 'date': "", 'file_path': path, 'ages': "", 'languages': ""}
        utterances = []
        for u in text:
            proto_tokens = re.split(r"([^\w]+)", u)
            proto_tokens = [proto_tokens.strip() for proto_tokens in proto_tokens if proto_tokens != "'"]
            utterance_tokens = []
            while proto_tokens:

                current_token = proto_tokens.pop(0)
                token = cfp._tokenize(current_token)

                if token:
                    utterance_tokens.append(token)

            # create utterance object
            utterances.append(nse.Utterance(utterance_tokens, speaker=None, timemarks=None, markers=None, tiers=None))

        return utterances, session_metadata
    except Exception as e:
        raise UfeExceptions(str(e), "Create session object", "32d6")

