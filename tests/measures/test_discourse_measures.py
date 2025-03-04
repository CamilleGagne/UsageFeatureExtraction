import noisy_speech_eval as nse
import os
from unittest.mock import patch, MagicMock

import usagefeatureextraction.transformations.nlp as nlp
import usagefeatureextraction.measures.discourse as discourse
import tests.test_helpers as th

current_dir = os.path.dirname(__file__)
TEST_DATA_PATH = os.path.join(os.path.dirname(current_dir), "test_data/")


# ============ TESTS PAUSES ============
def test_pauses_calculate():
    # Mock values
    mock_data = MagicMock()
    mock_data.count_filled_pauses.return_value = 2
    mock_data.count_unfilled_pauses.return_value = 3
    pause_types_mock = {"long_pauses": 1, "medium_pauses": 1, "short_pauses": 1, "total_pauses": 3}

    # Mock class method
    with patch('usagefeatureextraction.measures.discourse.Pauses._calculate_pause_types',
               return_value=pause_types_mock) as mock_calculate_pause_types:
        # instantiate class
        pause_instance = discourse.Pauses()
        pause_instance.calculate(mock_data, {})

        # Assert methods were called
        mock_data.count_filled_pauses.assert_called_once()
        mock_data.count_unfilled_pauses.assert_called_once()
        mock_calculate_pause_types.assert_called_once_with(mock_data)


def test_pauses_calculate_pause_types():
    data = nse.Session.from_chat(TEST_DATA_PATH + 'cha_files/simple_001-0.cha')
    pause_types = discourse.Pauses._calculate_pause_types(data)
    assert pause_types['short_pauses'] == 1
    assert pause_types['medium_pauses'] == 1
    assert pause_types['long_pauses'] == 1
    assert pause_types['total_pauses'] == 3


# ============ TESTS EXPRESSIONS ============
def test_expressions_calculate():
    data = th.make_session_object(["sigh I see a woman throat by the sink hmhmm."], {'en'})
    stats = discourse.Expressions().calculate(data, {'lang': 'en'})
    assert stats["nb_expressions"] == 3


def test_expressions_calculate_no_file():
    data = th.make_session_object(["sigh I see a woman throat by the sink hmhmm."], {'en'})
    stats = discourse.Expressions().calculate(data, {'lang': 'es'})
    assert stats["nb_expressions"] == 0


# ============ TESTS SPEECH ============
def test_speech_calculate():
    # Mock values
    mock_data = MagicMock()
    mock_data.duration.return_value = 1
    mock_data.count_empty_speech.return_value = 1
    mock_data.count_false_starts.return_value = 1
    mock_data.count_jargon.return_value = 1
    mock_data.count_overlaps.return_value = 1
    mock_data.count_unintelligible_sequences.return_value = 1

    speech_instance = discourse.Speech()
    speech_instance.calculate(mock_data, {})

    # Assert methods were called
    mock_data.duration.assert_called_once()
    mock_data.count_empty_speech.assert_called_once()
    mock_data.count_false_starts.assert_called_once()
    mock_data.count_jargon.assert_called_once()
    mock_data.count_overlaps.assert_called_once()
    mock_data.count_unintelligible_sequences.assert_called_once()

class TestReflexiveness:
    session = th.make_session_object(
        ["The woman (.), she is washing (...) the dishes.", "They (..) are getting (...) some cookies."], {'en'})
    data = nlp.Coreferences().execute(session, {'lang': 'en'})

    def test_coreferences_calculate(self):
        measures = discourse.Reflexiveness().calculate(self.data, {'lang': 'en'})

        assert measures is not None
        assert measures['nb_empty_coref'] == 1
        assert measures['nb_anaphoras'] == 1
        assert measures['nb_cataphoras'] == 0

    def test_extract_coref_chains(self):
        coref_list = discourse.Reflexiveness()._extract_coref_chains(self.data)

        assert coref_list is not None
        assert all(c['token_idx'] is not None for c in coref_list)
        assert all(c['utterance_idx'] is not None for c in coref_list)

    def test_calculate_empty_coref(self):
        coref_list = [{'index': 0, 'word': 'The', 'pos': 'DET', 'token_idx': 0, 'utterance_idx': 0},
                      {'index': 0, 'word': 'woman', 'pos': 'NOUN', 'token_idx': 1, 'utterance_idx': 0},
                      {'index': 0, 'word': 'she', 'pos': 'PRON', 'token_idx': 3, 'utterance_idx': 0},
                      {'index': 1, 'word': 'the', 'pos': 'DET', 'token_idx': 6, 'utterance_idx': 0},
                      {'index': 1, 'word': 'dishes', 'pos': 'NOUN', 'token_idx': 7, 'utterance_idx': 0},
                      {'index': 2, 'word': 'They', 'pos': 'PRON', 'token_idx': 0, 'utterance_idx': 1},
                      {'index': 3, 'word': 'cookies', 'pos': 'NOUN', 'token_idx': 3, 'utterance_idx': 1}]
        nb_coref = discourse.Reflexiveness()._calculate_empty_coref(coref_list)

        assert nb_coref is not None
        assert nb_coref == 1

    def test_calculate_endophoras(self):
        # Sentence is : "The woman, she is washing the dishes. She is using a towel. They are getting cookies, the kids.")
        coref_list = [
            {'index': 0, 'representative_text': 'The woman', 'is_representative': True, 'word': 'The', 'pos': 'DET',
             'token_idx': 0, 'utterance_idx': 0},{'index': 0, 'representative_text': 'The woman', 'is_representative': True,
             'word': 'woman', 'pos': 'NOUN', 'token_idx': 1, 'utterance_idx': 0},{'index': 0, 'representative_text': 'The woman',
             'word': 'she', 'pos': 'PRON', 'token_idx': 3, 'utterance_idx': 0},{'index': 1, 'representative_text': 'the dishes',
             'is_representative': True, 'word': 'the', 'pos': 'DET', 'token_idx': 6, 'utterance_idx': 0}, {'index': 1,
             'representative_text': 'the dishes','is_representative': True,'word': 'dishes','pos': 'NOUN','token_idx': 7,
             'utterance_idx': 0},{'index': 0, 'representative_text': 'The woman', 'word': 'She', 'pos': 'PRON', 'token_idx': 0,
             'utterance_idx': 1},{'index': 2, 'representative_text': 'a towel', 'is_representative': True, 'word': 'a', 'pos': 'DET',
             'token_idx': 3, 'utterance_idx': 1},{'index': 2, 'representative_text': 'a towel', 'is_representative': True,
             'word': 'towel','pos': 'NOUN', 'token_idx': 4, 'utterance_idx': 1},{'index': 3, 'representative_text': 'the kids',
             'word': 'They', 'pos': 'PRON','token_idx': 0, 'utterance_idx': 2},{'index': 4, 'representative_text': 'cookies',
             'is_representative': True, 'word': 'cookies','pos': 'NOUN', 'token_idx': 3, 'utterance_idx': 2},{'index': 3,
             'representative_text': 'the kids', 'is_representative': True,'word': 'the', 'pos': 'DET', 'token_idx': 5,
             'utterance_idx': 2},{'index': 3, 'representative_text': 'the kids','is_representative': True, 'word': 'kids',
             'pos': 'NOUN', 'token_idx': 6, 'utterance_idx': 2}]

        nb_anaphoras, nb_cataphoras = discourse.Reflexiveness()._calculate_endophoras(coref_list)

        assert nb_anaphoras == 2
        assert nb_cataphoras == 1
