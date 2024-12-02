import usagefeatureextraction.transformations.nlp as nlp
import tests.test_utils as tu
from stanza import Document, Pipeline

nlp_en = Pipeline(lang='en', processors='tokenize,pos', download_method=None)

def test_execute_nlp_en():
    data = tu.make_session_object(["sigh I see (...) a woman throat by the sink hmhmm."], {'en'})
    doc = nlp.Posttagging().execute(data, {'lang': 'en'})

    assert isinstance(doc, Document)
    assert doc.num_words == 11
    assert doc.num_tokens == 11
    assert len(doc.sentences) == 1
    assert doc.lang == 'en'


def test_execute_nlp_fr():
    data = tu.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
    doc = nlp.Posttagging().execute(data, {'lang': 'fr'})

    assert isinstance(doc, Document)
    assert doc.num_words == 9
    assert doc.num_tokens == 9
    assert len(doc.sentences) == 1
    assert doc.lang == 'fr'


def test_execute_nlp_no_language():
    data = tu.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
    doc = nlp.Posttagging().execute(data, {})

    assert isinstance(doc, Document)
    assert doc.num_words == 9
    assert doc.num_tokens == 9
    assert len(doc.sentences) == 1
    assert doc.lang == 'en'

def test_adjust_pos_tags():
    document = nlp_en("The woman's singing on the way home. They're walking that way throat.")
    adj_document = nlp.Posttagging._adjust_pos_tags(document, {'lang': 'en'})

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