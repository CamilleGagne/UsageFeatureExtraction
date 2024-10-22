import noisy_speech_eval as nse
from unittest.mock import patch, MagicMock

import usagefeatureextraction.measures.discourse as discourse
import usagefeatureextraction.srcreader.textreader as tr



#Transform test data into a session object
def helperSessions(text):
    utterances, session_metadata = tr.create_session_object(text, None)
    return nse.Session("test_file", utterances, session_metadata)

# ============ TESTS PAUSES ============
def test_pauses():
    # Mock values
    mock_data = MagicMock()
    mock_data.count_filled_pauses.return_value = 2
    mock_data.count_unfilled_pauses.return_value = 3
    pause_types_mock = {"long_pauses": 1, "medium_pauses": 1, "short_pauses": 1, "total_pauses": 3}

    # Mock class method
    with patch('usagefeatureextraction.measures.discourse.Pauses._calculate_pause_types',
               return_value=pause_types_mock) as mock_calculate_pause_types:

        #instantiate class
        pause_instance = discourse.Pauses()
        pause_instance.calculate(mock_data, {})

        #Assert methods were called
        mock_data.count_filled_pauses.assert_called_once()
        mock_data.count_unfilled_pauses.assert_called_once()
        mock_calculate_pause_types.assert_called_once_with(mock_data)


def test_calculate_pause_types():
    data = nse.Session.from_chat('../test_data/simple.cha')
    pause_types = discourse.Pauses._calculate_pause_types(data)
    assert pause_types['short_pauses'] == 1
    assert pause_types['medium_pauses'] == 1
    assert pause_types['long_pauses'] == 1
    assert pause_types['total_pauses'] == 3

# ============ TESTS EXPRESSIONS ============
def test_expressions_calculate():
    data = helperSessions(["sigh I see a woman throat by the sink hmhmm."])
    expressions_dict = discourse.Expressions().calculate(data, {'lang': 'en'})
    assert expressions_dict['number_expressions'] == 3


def test_expressions_calculate_no_file():
    data = helperSessions(["sigh I see a woman throat by the sink hmhmm."])
    expressions_dict = discourse.Expressions().calculate(data, {'lang': 'es'})
    assert expressions_dict['number_expressions'] == 0
