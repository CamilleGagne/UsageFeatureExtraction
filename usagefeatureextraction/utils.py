from os import path
import pandas as pd
import stanza
from datetime import datetime
import pickle
import re

import log_config
from usagefeatureextraction import config

logger = log_config.setup_logger()


#TODO: Read json or use the same format for all files
def get_list_items(config, list_name):
    """
    For a given list of either expressions, interjection or synonyms,
    return all items.

   :param config: Language of the file
   :param list_name: Name of the list to retrieve. List is either expression, interjection or synonyms and is in language_configurations
   :return: All items in the list
   """
    base_path = path.abspath("../language_configurations")
    language = config["lang"] if config and config["lang"] is not None else "en"
    file_path = path.join(base_path, language, list_name)

    item_list = []

    if path.exists(file_path):
        f = open(file_path, "r")

        for item in list(f):
            item = item.rstrip("\n\r")
            item_list.append(item)

        f.close()
        return item_list
    else:
        logger.error(f"No file found for {file_path}")
        return []


def create_df_from_dict(dictionary, category):
    """
    Transform a dictionary into a pandas multiindex dataframe. The category is the top level it is used to group the
    dictionary items. For example, A dict with 15 measures for syntax would be grouped under the category "syntax".

    :param dictionary: Dictionary of measures
    :param category: Name of the category for the dataframe
    :return: A multiindex dataframe
    """
    features = [*dictionary.keys()]
    data = [[*dictionary.values()]]
    columns = pd.MultiIndex.from_product([[category], features])

    return pd.DataFrame(data, columns=columns)


def download_stanza_models():
    """
    Download Stanza models in English and French. Should only be run once when installing the library.
    """
    try:
        stanza.download(lang='en')
        stanza.download(lang='fr')
        logger.info("Downloaded English and French models.")
    except Exception as e:
        logger.error("Error downloading models: ", e)


def read_pkl_to_df(file_path):
    """
    Reads a pickle file back into a multiindex dataframe with it's attribute.

    :param file_path: Path of the pickle file to read
    :return: A multiindex dataframe
    """
    if path.exists(file_path):
        with open(file_path, 'rb') as file:
            loaded_data = pickle.load(file)
            df = loaded_data['df']
            df.attrs = loaded_data['metadata']
        return df
    else:
        logger.error(f"Path {file_path} does not exist: ")


def create_dataframe(file_name):
    """
    Create a multiindex dataframe that as a column indicating the interview number.

    :param file_name: Name of the file
    :return: The dataframe and a list of attributes.
    """
    label, participant_id, interview_nb = extract_info_from_filename(file_name)

    base_df = pd.DataFrame([[interview_nb]], columns=pd.MultiIndex.from_tuples([("interview_nb", "")]))
    base_df.attrs["participant_id"] = participant_id
    base_df.attrs["label"] = label
    base_df.attrs["datasource"] = config.INPUT_PATH
    base_df.attrs["filename"] = file_name[:-4]
    base_df.attrs["creation_date"] = datetime.now().strftime("%m/%d/%Y, %H:%M:%S")

    return base_df


def extract_info_from_filename(filename):
    """
    Extracts the information contained in the filename. Files should be read with the following format:
    dx_id-interviewNumber
    Where dx indicates if the participant is CTRL or DEM

    :param filename: Name of the file
    :return: 3 strings: label, the participant id and the interview number
    """
    pattern = r"([a-zA-Z]+)_(\d+)-(\d+)\."
    match = re.match(pattern, filename)

    if match:
        label, participant_id, interview_number = match.groups()
    else:
        label, participant_id, interview_number = "dx", "id", "00"
        logger.error(f"Could not parse file name {filename}. Expected file name format is : DX_id-00")

    return label, participant_id, interview_number


def format_and_save(file_name, df):
    """
    Saves the dataframe in a pkl file. If there's already a pkl file for a given participant, append
    the data in the existing file and copy the metadata. Make sure the interview number is not the same.
   :param file_name: Name of the file
   :param df: Dataframe to save as a pickle file.
   """
    label, participant_id, interview_nb = extract_info_from_filename(file_name)
    file_path = path.join(config.OUTPUT_PATH, f"{label}_{participant_id}.pkl")

    try:
        if path.exists(file_path):
            existing_df = read_pkl_to_df(file_path)
            try:
                if interview_nb in existing_df["interview_nb"].values:
                    logger.warning(f"File named :{file_name} with interview number {interview_nb} already exists.")
                    return existing_df
                else:
                    final_df = pd.concat([existing_df, df], axis=0).reset_index(drop=True)
                    final_df.attrs = existing_df.attrs
                    format_df_and_save(final_df, file_path)
                    logger.info(f"Successfully extracted features for {file_name}")
            except Exception as e:
                print(e)
        else:
            format_df_and_save(df, file_path)
    except Exception as e:
        logger.error(f"Failed to extract features for {file_name}")


def format_df_and_save(df, file_path):
    """
    Separates the dataframe and its metadata to save as a dictionary in a pickle file.
    Thsi is the only way we can ensure the file's metadata is kept through the manipulations.

    :param df: Dataframe to save
    :param file_path: Path of the pickle file:
    """
    data_to_store = {
        'df': df,
        'metadata': df.attrs
    }
    with open(file_path, 'wb') as f:
        pickle.dump(data_to_store, f)