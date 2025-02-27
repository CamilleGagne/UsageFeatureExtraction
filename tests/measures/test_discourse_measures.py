import noisy_speech_eval as nse
import os
from unittest.mock import patch, MagicMock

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
