import os
from unittest.mock import patch

from usagefeatureextraction import utils


def test_get_list_items():
    test_base_path = os.path.abspath("language_configurations")

    with patch("os.path.abspath", return_value=test_base_path):
        lang_config = {"lang": "en"}
        list_name = "interjections.json"
        list_items = utils.get_list_items(lang_config, list_name)

        assert list_items == ['um', 'uhhuh', 'uhm', 'uh', 'mhm', 'oh']


def test_get_list_items_no_file_exists():
    test_base_path = os.path.abspath("language_configurations")

    with patch("os.path.abspath", return_value=test_base_path):
        lang_config = {"lang": "en"}
        list_name = "inexistante.cfg"

        list_items = utils.get_list_items(lang_config, list_name)

        assert list_items == []

#TODO: add test for extract_sentences_from_session, get_stanza_document