import os
import pytest

from usagefeatureextraction.srcreader.chareader import ChaReader
from usagefeatureextraction.srcreader.textreader import TextReader


def test_chareader():
    reader = ChaReader()
    content = reader.read(os.path.join("test_data", "simple_001-0.cha"), {})

    assert content
    assert len(content.participants) == 1
    for val in content.participants:
        assert val.code == 'PAR'


def test_chareader_no_file():
    reader = ChaReader()
    path = os.path.join("test_data", "simple_999-9.cha")
    with pytest.raises(FileNotFoundError) as excinfo:
        content = reader.read(path, {})

    assert str(excinfo.value) == f"Could not find file {path} (fa0a7fb9)"


def test_textreader():
    reader = TextReader()
    content = reader.read(os.path.join("test_data", "simple_text.txt"), {"lang": "en"})

    assert content


def test_textreader_no_file():
    reader = TextReader()
    path = os.path.join("test_data", "simple_nofile.txt")
    with pytest.raises(FileNotFoundError) as excinfo:
        content = reader.read(path, {"lang": "en"})

    assert str(excinfo.value) == f"Could not find file {path} (3abe0708)"
