import os
import noisy_speech_eval as nse

from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface

class ChaReader(SourceReaderInterface):

    def read(self, path: str, config: {}) -> str:
        print(os.getcwd())
        if not os.path.exists(path):
            raise FileNotFoundError()

        # TODO Aller chercheur seulement les participants à partir des rôles de l'entête
        chat = nse.Session.from_chat(path)

        return chat

