from stanza import Document, Pipeline
from unittest.mock import patch

import usagefeatureextraction.transformations.nlp as nlp
import tests.test_helpers as th

nlp_en = Pipeline(lang='en', processors='tokenize,pos', download_method=None)


def test_execute_nlp_en():
    data = th.make_session_object(["sigh I see (...) a woman throat by the sink hmhmm."], {'en'})
    with patch('usagefeatureextraction.transformations.nlp.Postagging._adjust_pos_tags',
               wraps=nlp.Postagging._adjust_pos_tags) as mock_postagging:
        doc = nlp.Postagging().execute(data, {'lang': 'en', "postagging_corrections": True})

    assert isinstance(doc, Document)
    assert doc.num_words == 11
    assert doc.num_tokens == 11
    assert len(doc.sentences) == 1
    assert doc.lang == 'en'
    mock_postagging.assert_called()


def test_execute_nlp_no_correction():
    data = th.make_session_object(["sigh I see (...) a woman throat by the sink hmhmm."], {'en'})

    with patch('usagefeatureextraction.transformations.nlp.Postagging._adjust_pos_tags',
               wraps=nlp.Postagging._adjust_pos_tags) as mock_postagging:
        doc = nlp.Postagging().execute(data, {'lang': 'en', "postagging_corrections": False})

        # Assert that _adjust_pos_tags was not called
        mock_postagging.assert_not_called()


def test_execute_nlp_fr():
    data = th.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
    doc = nlp.Postagging().execute(data, {'lang': 'fr'})

    assert isinstance(doc, Document)
    assert doc.num_words == 9
    assert doc.num_tokens == 9
    assert len(doc.sentences) == 1
    assert doc.lang == 'fr'


def test_execute_nlp_no_language():
    data = th.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
    doc = nlp.Postagging().execute(data, {})

    assert isinstance(doc, Document)
    assert doc.num_words == 9
    assert doc.num_tokens == 9
    assert len(doc.sentences) == 1
    assert doc.lang == 'en'


def test_adjust_pos_tags():
    document = nlp_en("The woman's singing on the way home. They're walking that way throat.")
    adj_document = nlp.Postagging._adjust_pos_tags(document, {'lang': 'en'})

    assert adj_document.sentences[0].words[3].lemma == "sing"
    assert adj_document.sentences[0].words[3].upos == 'VERB'
    assert adj_document.sentences[0].words[3].feats == 'Tense=Pres|VerbForm=Part'

    assert adj_document.sentences[0].words[2].lemma == "be"
    assert adj_document.sentences[0].words[2].upos == 'AUX'
    assert adj_document.sentences[0].words[2].feats == 'Mood=Ind|Number=Sing|Person=3|Tense=Pres|VerbForm=Fin'

    assert adj_document.sentences[1].words[1].lemma == 'be'
    assert adj_document.sentences[1].words[1].upos == 'AUX'
    assert len(adj_document.sentences[1].words) == 6
    assert "throat" not in adj_document.sentences[1].text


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


def test_execute_coreference():
    data = th.make_session_object(["The woman, she is washing the dishes. They are getting cookies."], {'en'})
    doc = nlp.Coreferences().execute(data, {'lang': 'en'})

    assert isinstance(doc, Document)
    assert all(word.coref_chains is not None for sentence in doc.sentences for word in sentence.words)
