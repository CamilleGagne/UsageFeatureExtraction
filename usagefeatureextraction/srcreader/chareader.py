import os
import noisy_speech_eval as nse

from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface

class ChaData():
    def __init__(self, text: str, chat):
        self.text = text
        self.chat = chat


class ChaReader(SourceReaderInterface):

    def read(self, path: str, config: {}) -> ChaData:
        print(os.getcwd())
        if not os.path.exists(path):
            raise FileNotFoundError()

        text = []

        # TODO Aller chercheur seulement les participants à partir des rôles de l'entête
        chat = nse.Session.from_chat(path)
        text.extend(["".join(ut.verbatim_string()) for ut in chat.utterances])
        text = os.linesep.join(text)

        return ChaData(text, chat)

