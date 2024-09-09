import os

from usagefeatureextraction.srcreader.chareader import ChaReader


def test_chareader():
    reader = ChaReader()
    content = reader.read(os.path.join("test_data", "simple.cha"), {})

    assert content