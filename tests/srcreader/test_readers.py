import os

from usagefeatureextraction.srcreader.chareader import ChaReader
from usagefeatureextraction.srcreader.textreader import TextReader


def test_chareader():
    reader = ChaReader()
    content = reader.read(os.path.join("test_data", "simple_001-0.cha"), {})

    assert content
    assert len(content.participants) == 1
    for val in content.participants:
        assert val.code == 'PAR'

def test_textreader():
    reader = TextReader()
    content = reader.read(os.path.join("test_data", "simple_text.txt"), {"lang": "en"})

    assert content
