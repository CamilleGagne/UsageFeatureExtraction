import os
import log_config

logger = log_config.setup_logger()

#TODO: Renommer le fichier 'utils' quand le dossier 'utils' ne sera plus necessaire et sera enleve

#Retourne une liste des expressions, interjections ou synonymes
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