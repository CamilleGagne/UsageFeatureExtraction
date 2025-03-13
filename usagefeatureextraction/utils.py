from os import path
import json
import stanza

from . import log_config
logger = log_config.setup_logger()


def download_stanza_models():
    """
    Download Stanza models in English and French. Should only be run once when installing the library.
    """
    try:
        stanza.download(lang="en", package=None, processors={"coref": "udcoref_xlm-roberta-lora"})
        stanza.download(lang='fr')
        logger.info("Downloaded English and French models.")
    except Exception as e:
        logger.error("Error downloading models: ", e, "(8c2fce0a)")
        raise e


def extract_sentences_from_session(data) -> list:
    """
    We use Stanza pretokenized pipeline, meaning that we are passing our own segmented utterances. Before calling a
    Stanza pipeline, we use this function to extract our token and create a list of list of sentences split by tokens.
    :param data: Session object
    :returns: List of sentences
    """
    text = []
    for utt in data:
        sentences = []
        for token in utt.verbatim_tokens:
            sentences.append(token.text)

        text.append(sentences)
    return text


def get_list_items(config, list_name) -> list:
    """
    For a given list of either expressions, interjection or synonyms,
    return all items.

   :param config: Language of the file
   :param list_name: Name of the list to retrieve. List is either expression, interjection or synonyms and is in language_configurations
   :return: All items in the list
   """
    base_path = path.abspath("./language_configurations")
    language = config["lang"] if config and config["lang"] is not None else "en"
    file_path = path.join(base_path, language, list_name)

    if not path.exists(file_path):
        logger.warning(f"No file found for {file_path}. Using file provided by the library (1f376892)")
        file_path = path.join(path.dirname(__file__), "language_configurations", language, list_name)

    if path.exists(file_path):
        file = open(file_path)
        data = json.load(file)

        return data[list_name[:-5]]
    else:
        logger.error(f"Something went wrong while retrieving file {file_path} (3d60ad7d)")
        return []


def get_stanza_document(processor, data, config) -> stanza.Document:
    lang = config["lang"] if config else 'en'
    text = extract_sentences_from_session(data)
    nlp = stanza.Pipeline(lang=lang, processors=processor, tokenize_pretokenized=True, download_method=None)

    return nlp(text)
