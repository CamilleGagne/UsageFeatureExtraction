import os
import noisy_speech_eval as nse

from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface
import log_config

logger = log_config.setup_logger()


class ChaReader(SourceReaderInterface):

    def read(self, path: str, config: {}) -> nse.Session:
        if not os.path.exists(path):
            logger.error(f"Could not find file {path} (fa0a7fb9)")
            raise FileNotFoundError(f"Could not find file {path} (fa0a7fb9)")

        chat = nse.Session.from_chat(path, participants=['PAR'])
        return chat
