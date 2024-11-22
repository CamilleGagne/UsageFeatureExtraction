import os, re

import noisy_speech_eval as nse
from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface


class TextReader(SourceReaderInterface):

    def read(self, path: str, config: {}) -> str:
        # Si ce n'est pas un chemin, on émule un reader de string pour les tests en retournant la chaîne en param
        if not os.path.exists(path):
            if os.pathsep in path:
                raise FileNotFoundError()
            else:
                return path

        with open(path, "r", encoding="UTF-8") as f:
            text_utterances = f.readlines()
        f.close()

        #TODO: definir "text_file"
        utterances, session_metadata = create_session_object(text_utterances, path)
        try:
            session = nse.Session("text_file", utterances, session_metadata)
        except Exception as e:
            print(e)

        return session


def create_session_object(text, path) -> tuple:
    # TODO Aller chercheur seulement les participants à partir des rôles de l'entête et completer cette section
    session_metadata = {'participants': [], 'date': "", 'file_path': path, 'ages': "", 'languages': ""}
    utterances = []
    for u in text:
        proto_tokens = re.split(r'(\W+)', u)
        proto_tokens = [proto_tokens.strip() for proto_tokens in proto_tokens]
        utterance_tokens = []
        while proto_tokens:

            current_token = proto_tokens.pop(0)

            #TODO: devrait utiliser nse._tokenize, mais inaccessible
            token = tokenize(current_token)

            if token:
                utterance_tokens.append(token)

        # create utterance object
        utterances.append(nse.Utterance(utterance_tokens,
                                        speaker=None, timemarks=None, markers=None, tiers=None))

    return utterances, session_metadata


def tokenize(current_token):
    # remove parentheses
    text = current_token.replace("(", "").replace(")", "")
    # Punctuation
    if re.match(r'[,.?!]', text):
        return nse.Token(text, nse.types.TokenType.PUNCTUATION)

    return nse.Word(text, nse.types.TokenType.WORD, nse.types.WordType.NORMAL)
