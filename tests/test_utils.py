from os import path
from unittest.mock import patch
from stanza import Document

from usagefeatureextraction import utils
import tests.test_helpers as th


class TestUtils:
    test_base_path = path.abspath("language_configurations")
    data = th.make_session_object(["This is a very good example to use in testing."], {'en'})

    def test_extract_sentences_from_session(self):
        sentences = utils.extract_sentences_from_session(self.data)

        assert sentences is not None
        assert isinstance(sentences, list)
        assert isinstance(sentences[0], list)
        assert len(sentences[0]) == 11

    def test_get_list_items_from_users_files(self):
        """
        This test mimics a user having created their own language configuration files and uses the folder located in tests.
        """
        lang_config = {"lang": "en"}
        list_name = "interjections.json"
        list_items = utils.get_list_items(lang_config, list_name)

        assert list_items == ['um', 'uhhuh', 'uhm', 'uh', 'mhm', 'oh', 'ah', 'eh']

    def test_get_list_items_wrong_path(self):
        """
        Here we mimic a user not having created its own language configuration files. We want to make sure the code
        defaults to the language configurations provided by UFE.
        """
        fake_path = path.abspath("language_config")
        with patch("os.path.abspath", return_value=fake_path):
            lang_config = {"lang": "en"}
            list_name = "interjections.json"

            list_items = utils.get_list_items(lang_config, list_name)

            assert list_items == ['um', 'uhhuh', 'uhm', 'uh', 'mhm', 'oh']

    def test_get_stanza_document(self):
        doc = utils.get_stanza_document('tokenize, pos', self.data, {"lang": "en"})

        assert doc is not None
        assert isinstance(doc, Document)
