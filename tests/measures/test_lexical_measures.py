import noisy_speech_eval as nse
from unittest.mock import patch, MagicMock

import usagefeatureextraction.measures.lexical as lexical
import tests.test_utils as utils

# ============ TESTS DISFLUENCIES ============
def test_disfluencies_count_repetitions():
    data = nse.Session.from_chat('../test_data/simple.cha')
    ngram_repetitions, nb_repetitions = lexical.Disfluencies._count_repetitions(data)
    assert ngram_repetitions is not None
    assert nb_repetitions == 0


def test_disfluencies_calculate():
    # Mock values
    mock_data = MagicMock()
    mock_data.nb_retracing.return_value = 20
    ngram_repetitions_mock = [[]]
    nb_repetitions_mock = 55

    #Mock class method
    with patch('usagefeatureextraction.measures.lexical.Disfluencies._count_repetitions',
               return_value=(ngram_repetitions_mock, nb_repetitions_mock)) as mock_count_repetitions:

        #Instantiate class
        disfluencies_instance = lexical.Disfluencies()
        disfluencies_instance.calculate(mock_data, {})

        #Assertions
        mock_data.count_retraced_sequences.assert_called_once()
        mock_count_repetitions.assert_called_once()

# ============ TESTS ERRORS ============
def test_errors_calculate():
    # Create mock object and assign value 1 for all of them
    mock_data = MagicMock()
    methods = [
        'count_abandoned_utterances',
        'count_agrammatic_utterances',
        'count_neologisms',
        'count_phonological_errors',
        'count_semantic_errors'
    ]

    for method in methods:
        setattr(mock_data, method, MagicMock(return_value=1))

    #Instantiate class instance
    errors_instance = lexical.Errors()
    errors_instance.calculate(mock_data, {})

    #Assert functions were called
    mock_data.count_abandoned_utterances.assert_called_once()
    mock_data.count_agrammatic_utterances.assert_called_once()
    mock_data.count_neologisms.assert_called_once()
    mock_data.count_phonological_errors.assert_called_once()
    mock_data.count_semantic_errors.assert_called_once()


# ============ TESTS FRAGMENTS ============
def test_fragments_calculate():
    #Mock Data
    mock_data = MagicMock()
    nb_incomplete_words_mock = 1
    nb_incomplete_phrases_mock = 1
    nb_interjections_mock = 1

    #Mock class methods
    with patch('usagefeatureextraction.measures.lexical.Fragments._count_incompletes',
               return_value=(nb_incomplete_words_mock, nb_incomplete_phrases_mock)) as mock_incomplete, \
            patch('usagefeatureextraction.measures.lexical.Fragments._count_interjections',
                  return_value=nb_interjections_mock) as mock_interjections:

        fragments_instance = lexical.Fragments()
        fragments_instance.calculate(mock_data, {})

        #Assert called once
        mock_incomplete.assert_called_once()
        mock_interjections.assert_called_once()


def test_fragments_count_interjections_from_list():
    data = utils.make_session_object(["mhm there is a woman uh in the kitchen."])
    no_interjections = lexical.Fragments()._count_interjections(data, {'lang': 'en'})
    assert no_interjections == 2


def test_fragments_count_interjections_from_list_no_file():
    data = utils.make_session_object(["mhm there is a woman uh in the kitchen."])
    no_interjections = lexical.Fragments()._count_interjections(data, {'lang': 'es'})
    assert no_interjections == 0


def test_fragment_count_incompletes():
    data = utils.make_session_object(["Two kids are on a bench getting..."])
    incomplete_words, incomplete_phrases = lexical.Fragments()._count_incompletes(data)
    assert incomplete_words == 0
    assert incomplete_phrases == 1

# ============ TESTS LEXICON ============
def test_lexicon_calculate():
    #Create mock object and assign value 1 for all of them
    mock_data = MagicMock()
    methods = [
        'closed_class_words',
        'mean_length_utterance',
        'nouns',
        'open_class_words',
        'pronouns',
        'terminator_count',
        'word_count',
        'words_per_minute'
    ]

    for method in methods:
        setattr(mock_data, method, MagicMock(return_value=1))

    lexicon_instance = lexical.Lexicon()
    lexicon_instance.calculate(mock_data, {})

    # Assert functions were called
    mock_data.count_closed_class_words.assert_called_once()
    mock_data.count_nouns.assert_called_once()
    mock_data.count_open_class_words.assert_called_once()
    mock_data.count_pronouns.assert_called_once()
    mock_data.count_utterance_terminators.assert_called_once()
    mock_data.count_words.assert_called_once()
    mock_data.words_per_minute.assert_called_once()

