import os

from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface

from pylangacq import read_chat


class ChaReader(SourceReaderInterface):

    def read(self, path: str, config: {}) -> str:
        print(os.getcwd())
        if not os.path.exists(path):
            raise FileNotFoundError()

        text = []

        # TODO Remplacer par l'objet Session quand le package sera publié
        # TODO Aller chercheur seulement les participants à partir des rôles de l'entête
        chat = read_chat(path)

        text.extend([" ".join(ut) for ut in chat.words(by_utterances=True)])

        return os.linesep.join(text)

