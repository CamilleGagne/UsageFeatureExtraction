import os
import noisy_speech_eval as nse

from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface


class ChaReader(SourceReaderInterface):

    def read(self, path: str, config: {}) -> nse.Session:
        print(os.getcwd())
        if not os.path.exists(path):
            raise FileNotFoundError()

        chat = nse.Session.from_chat(path, participants=['PAR'])
        return chat
