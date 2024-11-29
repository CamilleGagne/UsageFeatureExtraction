import os, stanza
import log_config

logger = log_config.setup_logger()

#Retourne une liste des expressions, interjections ou synonymes
def get_list_items(config, list_name):
    base_path = os.path.abspath("../language_configurations")
    language = config["lang"] if config and config["lang"] is not None else "en"
    file_path = os.path.join(base_path, language, list_name)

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

def download_stanza_models():
    try:
        stanza.download(lang='en')
        stanza.download(lang='fr')
        print("Downloaded English and French models.")
    except Exception as e:
        logger.error("Error downloading models: ", e)
