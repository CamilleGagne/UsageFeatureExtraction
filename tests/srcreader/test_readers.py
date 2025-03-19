import os
import pytest

from usagefeatureextraction.srcreader.chareader import ChaReader
from usagefeatureextraction.srcreader.textreader import TextReader
from usagefeatureextraction.dynexec.Orchestrator import UfeExceptions

current_dir = os.path.dirname(__file__)
TEST_DATA_PATH = os.path.join(os.path.dirname(current_dir), "test_data/")


class TestChaReader:
    def test_chareader(self):
        reader = ChaReader()
        content = reader.read(TEST_DATA_PATH + "cha_files/simple_001-0.cha", {})

        assert content
        assert len(content.participants) == 1
        for val in content.participants:
            assert val.code == 'PAR'

    def test_chareader_no_file(self):
        reader = ChaReader()
        path = TEST_DATA_PATH + "simple_999-9.cha"
        with pytest.raises(FileNotFoundError) as excinfo:
            content = reader.read(path, {})

        assert str(excinfo.value) == f"Could not find file {path} (fa0a7fb9)"


class TestTextReader:
    def test_textreader(self):
        reader = TextReader()
        content = reader.read(TEST_DATA_PATH + "text_files/simple_text.txt", {"lang": "en"})

        assert content

    def test_textreader_no_file(self):
        reader = TextReader()
        path = TEST_DATA_PATH + "simple_nofile.txt"
        with pytest.raises(UfeExceptions) as excinfo:
            content = reader.read(path, {"lang": "en"})

        assert str(excinfo.value.message) == f"Could not find file {path} (3abe0708)"
