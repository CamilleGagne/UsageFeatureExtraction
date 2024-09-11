import os

from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface


class TextReader(SourceReaderInterface):

    def read(self, path: str, config: {}) -> str:
        # Si ce n'est pas un chemin, on émule un reader de string pour les tests en retournant la chaîne en param
        if not os.path.exists(path):
            if os.pathsep in path:
                raise FileNotFoundError()
            else:
                return path

        # TODO Remplacer par l'objet Session quand le package sera publié
        # TODO Aller chercheur seulement les participants à partir des rôles de l'entête
        with open(path, "r", encoding="UTF-8") as f:
            text = f.readlines()

        return os.linesep.join(text)

