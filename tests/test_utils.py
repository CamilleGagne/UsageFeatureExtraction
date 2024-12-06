import pandas as pd
import os
import pytest
from unittest.mock import patch

from usagefeatureextraction import utils, config


def test_get_list_items():
    test_base_path = os.path.abspath("language_configurations")

    with patch("os.path.abspath", return_value=test_base_path):
        lang_config = {"lang": "en"}
        list_name = "interjections.cfg"
        list_items = utils.get_list_items(lang_config, list_name)

        assert list_items == ['um', 'uhhuh', 'uhm', 'uh', 'mhm', 'oh']


def test_get_list_items_no_file_exists():
    test_base_path = os.path.abspath("language_configurations")

    with patch("os.path.abspath", return_value=test_base_path):
        lang_config = {"lang": "en"}
        list_name = "inexistante.cfg"

        list_items = utils.get_list_items(lang_config, list_name)

        assert list_items == []


def test_create_df_from_dict():
    category = "Category 1"
    dictionary = {
        "first_item": "one",
        "second_item": "two",
        "third_item": "three"
    }
    df = utils.create_df_from_dict(dictionary, category)

    assert isinstance(df, pd.DataFrame)
    assert df.shape == (1, 3)
    assert list(df.columns) == [('Category 1', 'first_item'), ('Category 1', 'second_item'),
                                ('Category 1', 'third_item')]


def test_extract_info_from_filename():
    filename = "type_001-01.cha"
    label, participant_id, interview_number = utils.extract_info_from_filename(filename)

    assert label == "type"
    assert participant_id == "001"
    assert interview_number == "01"


def test_extract_info_from_filename_wrong_filename_format():
    filename = "typeid"
    label, participant_id, interview_number = utils.extract_info_from_filename(filename)

    assert label == "dx"
    assert participant_id == "id"
    assert interview_number == "00"


def test_read_pkl_to_df():
    df = utils.read_pkl_to_df(os.path.join("test_data", "test_out_data", "READ_pickle-01.pkl"))

    assert isinstance(df, pd.DataFrame)
    assert df.shape == (1, 5)
    assert (list(df.columns) == [('interview_nb', ''), ('lexical', 'lexical_1'), ('lexical', 'lexical_2'), ('discourse', 'discourse_1'),
     ('discourse', 'discourse_2')])
    assert df.attrs is not None
    assert df.attrs["label"] == "READ"
    assert df.attrs["participant_id"] == "pickle"
    assert df.attrs["datasource"] == "test_out_data"
    assert df.attrs["filename"] == 'READ_pickle-01'
    assert df.attrs["creation_date"] is not None


def test_create_dataframe():
    df = utils.create_dataframe('label_001-01.cha')

    assert isinstance(df, pd.DataFrame)
    assert df.shape == (1, 1)
    assert list(df.columns) == [('interview_nb', '')]
    assert df['interview_nb'].iloc[0] == '01'
    assert df.attrs is not None
    assert df.attrs["label"] == "label"
    assert df.attrs["participant_id"] == "001"
    assert df.attrs["datasource"] == "test_data"
    assert df.attrs["filename"] == 'label_001-01'
    assert df.attrs["creation_date"] is not None


def test_format_and_save_no_file_exists():
    """
    USE CASE: We run the pipeline on a participant's first interview and create a pkl file with the data calculated.
    """
    filename = 'CTRL_222-0.cha'
    df = create_discourse_lexical_df(filename)

    utils.format_and_save(filename, df)

    created_file_path = os.path.join(config.OUTPUT_PATH, 'CTRL_222.pkl')
    assert os.path.exists(created_file_path)
    retrieved_df = utils.read_pkl_to_df(created_file_path)
    assert isinstance(retrieved_df, pd.DataFrame)
    assert retrieved_df.shape == (1, 5)
    assert (list(retrieved_df.columns) == [('interview_nb', ''), ('lexical', 'lexical_1'), ('lexical', 'lexical_2'),
                                           ('discourse', 'discourse_1'), ('discourse', 'discourse_2')])
    assert retrieved_df['interview_nb'].iloc[0] == '0'
    assert retrieved_df.attrs is not None
    assert retrieved_df.attrs["label"] == "CTRL"
    assert retrieved_df.attrs["participant_id"] == "222"
    assert retrieved_df.attrs["datasource"] == "test_data"
    assert retrieved_df.attrs["filename"] == 'CTRL_222-0'
    assert retrieved_df.attrs["creation_date"] is not None

    # We delete the file previously created now that the test is done.
    os.remove(created_file_path)


def test_format_and_save_file_exists(handle_pickle_test_file):
    """
    USE CASE: We run the pipeline on a participant's second interview. The data calculated is added to the existing
    pickle file. A new row with the new interview number should be added. We use the fixture function to ensure the
    expected file is created before the test is ran, and is deleted after.
    """

    filename = 'CTRL_222-01.cha'
    new_df = utils.create_dataframe(filename)

    # We add the same measures, to mimic it being captured in a second interview
    discourse = {
        'discourse_1': 0,
        'discourse_2': 0
    }
    columns = pd.MultiIndex.from_product([["discourse"], [*discourse.keys()]])
    df = pd.DataFrame([[*discourse.values()]], columns=columns)
    final_df = pd.concat([new_df, df], axis=1)
    final_df.attrs = new_df.attrs

    # Function we are testing
    utils.format_and_save(filename, final_df)

    created_file_path = os.path.join(config.OUTPUT_PATH, 'CTRL_222.pkl')
    retrieved_df = utils.read_pkl_to_df(created_file_path)
    assert os.path.exists(created_file_path)
    assert isinstance(retrieved_df, pd.DataFrame)
    assert retrieved_df.shape == (2, 5)
    assert retrieved_df.columns.tolist() == [('interview_nb', ''), ('lexical', 'lexical_1'), ('lexical', 'lexical_2'),
                                             ('discourse', 'discourse_1'), ('discourse', 'discourse_2')]
    assert retrieved_df['interview_nb'].iloc[0] == '0'
    assert retrieved_df['interview_nb'].iloc[1] == '01'
    assert retrieved_df.attrs is not None
    assert retrieved_df.attrs["label"] == "CTRL"
    assert retrieved_df.attrs["participant_id"] == "222"
    assert retrieved_df.attrs["datasource"] == "test_data"
    assert retrieved_df.attrs["filename"] == 'CTRL_222-0'
    assert retrieved_df.attrs["creation_date"] is not None


def create_discourse_lexical_df(filename):
    """
    Helper function that makes a specific dataframe so we can test how different functions interact with it.
    Returns a dictionary with two keys: df and attributes
    """
    base_df = utils.create_dataframe(filename)

    # Add 2 lexical measures to our dataframe
    lexical = {
        'lexical_1': 0,
        'lexical_2': 0
    }
    columns = pd.MultiIndex.from_product([["lexical"], [*lexical.keys()]])
    first_df = pd.DataFrame([[*lexical.values()]], columns=columns)
    df2 = pd.concat([base_df, first_df], axis=1)

    # Add a 2 discourse measures to our dataframe
    discourse = {
        'discourse_1': 0,
        'discourse_2': 0
    }
    columns2 = pd.MultiIndex.from_product([["discourse"], [*discourse.keys()]])
    df3 = pd.DataFrame([[*discourse.values()]], columns=columns2)
    final_df = pd.concat([df2, df3], axis=1)

    #Add metadata
    final_df.attrs = base_df.attrs

    return final_df


@pytest.fixture
def handle_pickle_test_file():
    '''
    When passed as an argument, this function creates a pickle file before the test is executed and deletes it after.
    Code written before keyword 'yield' is executed before the test and code written after keyword 'yield'
    is executed after the test.
    '''
    filename = 'CTRL_222-0.pkl'
    filepath = os.path.join(config.OUTPUT_PATH, 'CTRL_222.pkl')
    df = create_discourse_lexical_df(filename)

    utils.format_df_and_save(df, filepath)

    yield filepath

    if os.path.exists(filepath):
        os.remove(filepath)
