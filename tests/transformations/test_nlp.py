from unittest.mock import patch
from noisy_speech_eval import Session

import usagefeatureextraction.transformations.nlp as nlp
import tests.test_helpers as th


class TestNlp:
    def test_execute_nlp_en_with_corrections(self):
        data = th.make_session_object(["sigh I see (...) a woman throat by the sink hmhmm."], {'en'})
        with patch('usagefeatureextraction.transformations.nlp.Postagging._adjust_pos_tags',
                   wraps=nlp.Postagging._adjust_pos_tags) as mock_postagging:
            doc = nlp.Postagging().execute(data, {'lang': 'en', "postagging_corrections": True})

            assert isinstance(doc, Session)
            assert all(vt.pos is not None for utt in doc.utterances for vt in utt.verbatim_tokens)
            mock_postagging.assert_called()

    def test_execute_nlp_no_correction(self):
        data = th.make_session_object(["sigh I see (...) a woman throat by the sink hmhmm."], {'en'})

        with patch('usagefeatureextraction.transformations.nlp.Postagging._adjust_pos_tags',
                   wraps=nlp.Postagging._adjust_pos_tags) as mock_postagging:
            doc = nlp.Postagging().execute(data, {'lang': 'en', "postagging_corrections": False})

            # Assert that _adjust_pos_tags was not called
            mock_postagging.assert_not_called()

    def test_execute_nlp_fr(self):
        data = th.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
        doc = nlp.Postagging().execute(data, {'lang': 'fr'})

        assert isinstance(doc, Session)
        assert all(vt.pos is not None for utt in doc.utterances for vt in utt.verbatim_tokens)

    def test_execute_nlp_no_language(self):
        data = th.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
        doc = nlp.Postagging().execute(data, {})

        assert isinstance(doc, Session)
        assert all(vt.pos is not None for utt in doc.utterances for vt in utt.verbatim_tokens)

    def test_adjust_pos_tags(self):
        data = th.make_session_object(["The woman's singing on the way home.", "They're walking that way throat."],
                                      {'en'})
        doc = nlp.Postagging().execute(data, {'lang': 'en', "postagging_corrections": False})
        adj_document = nlp.Postagging._adjust_pos_tags(doc, {'lang': 'en'})

        assert adj_document is not None
        assert isinstance(adj_document, Session)
        assert all(token.text != "throat" for utt in doc.utterances for token in utt.tokens)
        assert all(vt.text != "throat" for utt in doc.utterances for vt in utt.verbatim_tokens)

        #NSE ne separe pas les tokens selon les apostrophes. They're est mis dans un seul token.
        #assert adj_document.utterances[0].verbatim_tokens[3].pos == 'PART'
        #assert adj_document.utterances[0].verbatim_tokens[12].pos == 'AUX'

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

    def test_execute_coreference(self):
        data = th.make_session_object(["The woman, she is washing the dishes.", "They are getting cookies."], {'en'})
        data = nlp.Coreferences().execute(data, {'lang': 'en'})

        assert isinstance(data, Session)
        assert all(tokens.coref_chains is not None for utt in data.utterances for tokens in utt.tokens)

    def test_execute_constituent(self):
        data = th.make_session_object(["The woman, she is washing the dishes.", "They are getting cookies."], {'en'})
        data = nlp.Constituents().execute(data, {'lang': 'en'})

        assert isinstance(data, Session)
        assert all(utt.constituents is not None for utt in data.utterances)
