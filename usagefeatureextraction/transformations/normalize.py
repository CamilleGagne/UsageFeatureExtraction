import re, os

import log_config
import noisy_speech_eval as nse
from usagefeatureextraction.dynexec.TransformationInterface import TransformationInterface

logger = log_config.setup_logger()

class Lexicon(TransformationInterface):

    def execute(self, data, config: {}) -> str:
        try:
            if config.get("lang") == 'fr':
                data = Lexicon._remove_leading_zero(data)
                #data = Lexicon._add_back_hyphen(data)

            #data = Lexicon._remove_synonymes (data, config)
        except Exception as e:
            print(e)

        return data

    @staticmethod
    # In the french transcripts, some words starts with the character '0'. We will remove it
    def _remove_leading_zero(data):
        p = re.compile(r'(\b0)([a-zA-ZÀ-ÿ0-9_-])')
        for ut in data.utterances:
            for vt in ut.verbatim_tokens:
                if p.match(vt.text):
                    vt.text = re.sub(p, r"\2", vt.text)

        return data

    @staticmethod
    # In some french transcripts, composed word such as "cerf-volant" are written as following "cerf+volant"
    # We change it to its normal form "cerf-volant"
    #TODO: est ce que cert volant va etre conserve dans le meme format ou separe? Devrait peut etre etre avant le reader?
    def _add_back_hyphen(data):
        '''
        In some french transcripts, composed word such as "cerf-volant" are written as following "cerf+volant"
        Dans l'ancienne version de usAge, on changeait le tout pour cerf-volant, mais dans la nouvelle version avec le txtReader,
        cerf+volant devient 3 tokens.
        '''
        raise NotImplementedError

    '''
    TODO: Pourquoi est-ce qu'on veut faire ca? Pour normaliser ou observer les synonymes utilises?
    # This function is used to reduce synonyms to one single word. This task is mainly to reduce complexity of POS tags when analyzing 
    # basic syntaxic patterns. 
    # NOTE : We also keep track of non- synonym reduced transcripts, since valuable information can be found within synonyms.
    #
    # A configuration file should define rules for reducing synonyms.
    # Here's an example of a configuration file. All words assigned to the word 'women' will be changed for 'women':
    # {
    #   "women": ["girl", "mother", "wife"]
    # }
    @staticmethod
    def _remove_synonymes(data, config):
        nb_expressions = 0
        synonym_list = get_item_list(config, 'synonyms.json')
        text = extract_text(data)

        for curr_synonym in synonym_list.keys():
            pattern = r"\b(" + '|'.join(synonym_dict[curr_synonym]) + r")\b"
            nb_synonyms += len(re.findall(pattern, clean_syn, re.IGNORECASE))
            clean_syn = re.sub(pattern, curr_synonym, clean_syn, re.IGNORECASE)
    '''


def extract_text(data):
    text = ""
    for ut in data.utterances:
        for vt in ut.verbatim_tokens:
            if vt.token_type == nse.TokenType.WORD or vt.token_type == nse.TokenType.PUNCTUATION:
                text += " " + vt.text


    return text

def get_item_list(config, config_type):

    base_path = os.path.abspath("../language_configurations")
    language = config.get("lang") if config and config.get("lang") is not None else "en"
    file_path = os.path.join(base_path, language, config_type)

    item_list = []

    if os.path.exists(file_path):
        f = open(file_path, "r")

        for item in list(f):
            item = item.rstrip("\n\r")
            item_list.append(item)

        f.close()
        return item_list
    else:
        logger.error(f"No file found for {file_path}")
        return []
