import os
from unittest.mock import patch
from stanza import Document

from usagefeatureextraction import utils
import tests.test_helpers as th

class TestUtils:
    test_base_path = os.path.abspath("language_configurations")
    data = th.make_session_object(["This is a very good example to use in testing."], {'en'})

    def test_extract_sentences_from_session(self):
        sentences = utils.extract_sentences_from_session(self.data)

        assert sentences is not None
        assert isinstance(sentences, list)
        assert isinstance(sentences[0], list)
        assert len(sentences[0]) == 11

    def test_get_list_items(self):

        with patch("os.path.abspath", return_value=self.test_base_path):
            lang_config = {"lang": "en"}
            list_name = "interjections.json"
            list_items = utils.get_list_items(lang_config, list_name)

            assert list_items == ['um', 'uhhuh', 'uhm', 'uh', 'mhm', 'oh']


    def test_get_list_items_no_file_exists(self):
        with patch("os.path.abspath", return_value=self.test_base_path):
            lang_config = {"lang": "en"}
            list_name = "inexistante.cfg"

            list_items = utils.get_list_items(lang_config, list_name)

            assert list_items == []

    def test_get_stanza_document(self):
        doc = utils.get_stanza_document('tokenize, pos', self.data, {"lang":"en"})

        assert doc is not None
        assert isinstance(doc, Document)

