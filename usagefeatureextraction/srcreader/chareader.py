import os
import noisy_speech_eval as nse
from noisy_speech_eval.modules import chat_file_parser as cfp

from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface
from usagefeatureextraction.dynexec.Orchestrator import UfeExceptions
from .. import log_config

logger = log_config.setup_logger()


class ChaReader(SourceReaderInterface):

    def read(self, path: str, config: {}) -> nse.Session:
        if not os.path.exists(path):
            logger.error(f"Could not find file {path} (fa0a7fb9)")
            raise FileNotFoundError(f"Could not find file {path} (fa0a7fb9)")

        try:
            chat = nse.Session.from_chat(path, participants=['PAR'])

            # NSE doesn't split contractions, so tokens like 'They're' are processed as one.
            # We need to split them and make the particle a NSE.word
            for idx, utt in enumerate(chat.utterances):
                for ix, token in enumerate(utt.tokens):
                    if "'" in token.text:
                        words = token.text.split("'")
                        token.text = words[0]
                        new_token = cfp._tokenize(words[1])
                        chat.utterances[idx].tokens.insert(ix+1, new_token)

            return chat
        except Exception as e:
            raise UfeExceptions(str(e).split(":")[0], "CHAT reader - NSE", "b34c")



