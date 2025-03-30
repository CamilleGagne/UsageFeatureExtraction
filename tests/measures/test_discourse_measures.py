import os
from unittest.mock import patch, MagicMock

import usagefeatureextraction.transformations.nlp as nlp
import usagefeatureextraction.measures.discourse as discourse
import tests.test_helpers as th

current_dir = os.path.dirname(__file__)
TEST_DATA_PATH = os.path.join(os.path.dirname(current_dir), "test_data/")


class TestPauses:
    def test_pauses_calculate(self):
        # Test that we call the functions from NSE that allow us to calculate data related to pauses.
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

    def test_pauses_calculate_pause_types(self):
        session = th.make_session_object(
            ["The woman (.), she is washing (...) the dishes.", "They (..) are getting (...) some cookies."], {'en'})
        nlp_processor = nlp.NlpProcessing()
        data = nlp_processor.execute(session, {'lang': 'en'}, "tokenize,pos,constituency")
        pauses = discourse.Pauses._calculate_pause_types(data)

        assert pauses['SHORT_pauses_nb'] == 1
        assert pauses['SHORT_pauses_PRON'] == 1
        assert pauses['MEDIUM_pauses_nb'] == 1
        assert pauses['MEDIUM_pauses_AUX'] == 1
        assert pauses['LONG_pauses_nb'] == 2
        assert pauses['LONG_pauses_DET'] == 2
        assert pauses['total_pauses_nb'] == 4


class TestExpressions:
    def test_expressions_calculate(self):
        data = th.make_session_object(["sigh I see a woman throat by the sink hmhmm."], {'en'})
        stats = discourse.Expressions().calculate(data, {'lang': 'en'})
        assert stats["nb_expressions"] == 3

    def test_expressions_calculate_no_file(self):
        data = th.make_session_object(["sigh I see a woman throat by the sink hmhmm."], {'en'})
        stats = discourse.Expressions().calculate(data, {'lang': 'es'})
        assert stats["nb_expressions"] == 0


class TestSpeech:
    def test_speech_calculate(self):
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


class TestReferenceChain:
    session = th.make_session_object(
        ["The woman (.), she is washing (...) the dishes.", "They (..) are getting (...) some cookies."], {'en'})
    data = nlp.NlpProcessing().execute(session, {'lang': 'en'}, "tokenize, pos, coref")
    ReferenceChain = discourse.ReferenceChain(data)

    def test_coreferences_calculate(self):
        measures = self.ReferenceChain.calculate(self.data, {'lang': 'en'})

        assert measures is not None
        assert len(measures) == 9

    def test_extract_coref_chains(self):
        session = th.make_session_object(
            ["The woman (.), she is washing (...) the dishes.", "They (..) are getting (...) some cookies."], {'en'})
        data = nlp.NlpProcessing().execute(session, {'lang': 'en'}, "tokenize,pos,coref")
        coref_list = discourse.ReferenceChain._extract_coref_chains(data)

        assert coref_list is not None
        assert all(c['token_idx'] is not None for c in coref_list)
        assert all(c['utterance_idx'] is not None for c in coref_list)


    def test_calculate_missing_referent(self):
        nb_coref = self.ReferenceChain._calculate_missing_referent()

        assert nb_coref is not None
        assert nb_coref == 1

    def test_calculate_endophoras(self):
        session = th.make_session_object(
            ["The woman, she is washing the dishes.", "She is using a towel.", "They are getting cookies, the kids."],
            {'en'})
        data = nlp.NlpProcessing().execute(session, {'lang': 'en'},"tokenize,pos,coref")
        ref_chain = discourse.ReferenceChain(data)
        nb_anaphoras, nb_cataphoras = ref_chain._calculate_endophoras()

        assert nb_anaphoras == 2
        assert nb_cataphoras == 1

    def test_calculate_coref_mean_length(self):
        coref_length = self.ReferenceChain._calculate_coref_mean_length()

        assert coref_length == 1.25

    def test_calculate_coreference_ratio(self):
        coref_ratio = self.ReferenceChain._calculate_coreference_ratio()

        assert coref_ratio is not None
        assert coref_ratio == 2.0

    def test_calculate_chain_count(self):
        chain_count = self.ReferenceChain._calculate_chain_count()

        assert chain_count is not None
        assert chain_count['coref_length_1'] == 3
        assert chain_count['coref_length_2'] == 1

    def test_calculate_coref_density(self):
        coref_density = self.ReferenceChain._calculate_coreference_density()

        assert coref_density == 0.667

    def test_calculate_coref_mean_distance(self):
        coref_mean_distance = self.ReferenceChain._calculate_coreference_mean_distance()

        assert coref_mean_distance is not None
        assert coref_mean_distance == 0.4

