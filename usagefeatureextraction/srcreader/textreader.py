import os, re

import noisy_speech_eval as nse
from usagefeatureextraction.dynexec.SourceReaderInterface import SourceReaderInterface


class TextReader(SourceReaderInterface):

    def read(self, path: str, config: {}):
        if not os.path.exists(path):
            raise FileNotFoundError()

        with open(path, "r", encoding="UTF-8") as f:
            text_utterances = f.readlines()
        f.close()

        language = {config['lang']} if config['lang'] else {'en'}
        #TODO: definir "text_file"
        utterances, session_metadata = create_session_object(text_utterances, path)

        session = nse.Session("text_file", utterances, session_metadata, language)

        return session


def create_session_object(text, path) -> tuple:
    session_metadata = {'participants': [], 'date': "", 'file_path': path, 'ages': "", 'languages': ""}
    utterances = []
    for u in text:
        proto_tokens = re.split(r'(\W+)', u)
        proto_tokens = [proto_tokens.strip() for proto_tokens in proto_tokens]
        utterance_tokens = []
        while proto_tokens:

            current_token = proto_tokens.pop(0)

            #TODO: devrait utiliser nse.modules.chat_file_parser._tokenize(current_token), mais inaccessible
            token = tokenize(current_token)

            if token:
                utterance_tokens.append(token)

        # create utterance object
        utterances.append(nse.Utterance(utterance_tokens, speaker=None, timemarks=None, markers=None, tiers=None))

    return utterances, session_metadata


def tokenize(current_token):

    pause = re.match(r"\((\.+)\)", current_token)
    if pause:
        # Pause type is determined by the number of dots
        if len(pause.group(1)) == 1:
            return nse.Pause(current_token, nse.PauseType.SHORT)
        elif len(pause.group(1)) == 2:
            return nse.Pause(current_token, nse.PauseType.MEDIUM)
        elif len(pause.group(1)) == 3:
            return nse.Pause(current_token, nse.PauseType.LONG)
        else:
            raise ValueError("Pause length is invalid: " + current_token)

    # remove parentheses
    text = current_token.replace("(", "").replace(")", "")
    # Punctuation
    if re.match(r'[,.?!]', text):
        return nse.Token(text, nse.types.TokenType.PUNCTUATION)

    return nse.Word(text, nse.types.WordType.NORMAL)
