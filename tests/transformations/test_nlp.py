from unittest.mock import patch
from noisy_speech_eval import Session

import usagefeatureextraction.transformations.nlp as nlp
import tests.test_helpers as th


class TestNlpProcessing:
    def test_execute_nlp_en_with_corrections(self):
        data = th.make_session_object(["sigh I see (...) a woman throat by the sink hmhmm."], {'en'})
        with patch('usagefeatureextraction.transformations.nlp.NlpProcessing._adjust_pos_tags',
                   wraps=nlp.NlpProcessing._adjust_pos_tags) as mock_postagging:
            doc = nlp.NlpProcessing().execute(data, {'lang': 'en', "postagging_corrections": True}, "tokenize, pos")

            assert isinstance(doc, Session)
            assert all(vt.pos is not None for utt in doc.utterances for vt in utt.verbatim_tokens)
            mock_postagging.assert_called()

    def test_execute_nlp_no_correction(self):
        data = th.make_session_object(["sigh I see (...) a woman throat by the sink hmhmm."], {'en'})

        with patch('usagefeatureextraction.transformations.nlp.NlpProcessing._adjust_pos_tags',
                   wraps=nlp.NlpProcessing._adjust_pos_tags) as mock_postagging:
            doc = nlp.NlpProcessing().execute(data, {'lang': 'en', "postagging_corrections": False}, "tokenize, pos")

            # Assert that _adjust_pos_tags was not called
            mock_postagging.assert_not_called()

    def test_execute_nlp_fr(self):
        data = th.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
        doc = nlp.NlpProcessing().execute(data, {'lang': 'fr'}, "tokenize, pos")

        assert isinstance(doc, Session)
        assert all(vt.pos is not None for utt in doc.utterances for vt in utt.verbatim_tokens)

    def test_execute_nlp_no_language(self):
        data = th.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
        doc = nlp.NlpProcessing().execute(data, {}, "tokenize, pos")

        assert isinstance(doc, Session)
        assert all(vt.pos is not None for utt in doc.utterances for vt in utt.verbatim_tokens)

    def test_adjust_pos_tags(self):
        data = th.make_session_object(["The woman's singing on the way home.", "They're walking that way throat."],
                                      {'en'})
        adj_document = nlp.NlpProcessing().execute(data, {'lang': 'en', "postagging_corrections": True},
                                                   "tokenize, pos")

        assert adj_document is not None
        assert isinstance(adj_document, Session)
        assert all(token.text != "throat" for utt in adj_document.utterances for token in utt.tokens)
        assert all(vt.text != "throat" for utt in adj_document.utterances for vt in utt.verbatim_tokens)
        assert adj_document.utterances[0].verbatim_tokens[2].pos == 'AUX'
        assert adj_document.utterances[1].verbatim_tokens[1].pos == 'AUX'


def test_execute_coreference():
    data = th.make_session_object(["The woman, she is washing the dishes.", "They are getting cookies."], {'en'})
    data = nlp.NlpProcessing().execute(data, {'lang': 'en'}, "tokenize, pos, coref")

    assert isinstance(data, Session)
    assert all(tokens.coref_chains is not None for utt in data.utterances for tokens in utt.tokens)


def test_execute_constituent():
    data = th.make_session_object(["The woman, she is washing the dishes.", "They are getting cookies."], {'en'})
    data = nlp.NlpProcessing().execute(data, {'lang': 'en'}, "tokenize, pos, constituency")

    assert isinstance(data, Session)
    assert all(utt.constituents is not None for utt in data.utterances)


'''
Not needed for now
def test_execute_dependencies_en():
    data = th.make_session_object(["She is washing the dishes."], {'en'})
    doc = nlp.Dependencies().execute(data, {'lang': 'en'})

    th.pretty_print_dependencies(doc)

    assert isinstance(doc, Document)
    assert all(word.head is not None for sentence in doc.sentences for word in sentence.words)
    assert all(word.deprel is not None for sentence in doc.sentences for word in sentence.words)

'''
