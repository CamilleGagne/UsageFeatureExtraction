import usagefeatureextraction.transformations.nlp as nlp
import tests.test_utils as tu
from stanza import Document


def test_execute_nlp_en():
    data = tu.make_session_object(["sigh I see (...) a woman throat by the sink hmhmm."], {'en'})
    doc = nlp.NaturalLanguageProcessing().execute(data, {'lang': 'en'})

    assert isinstance(doc, Document)
    assert doc.num_words == 11
    assert doc.num_tokens == 11
    assert len(doc.sentences) == 1
    assert doc.lang == 'en'


def test_execute_nlp_fr():
    data = tu.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
    doc = nlp.NaturalLanguageProcessing().execute(data, {'lang': 'fr'})

    assert isinstance(doc, Document)
    assert doc.num_words == 9
    assert doc.num_tokens == 9
    assert len(doc.sentences) == 1
    assert doc.lang == 'fr'


def test_execute_nlp_no_language():
    data = tu.make_session_object(["Il y a un enfant sur un banc."], {'fr'})
    doc = nlp.NaturalLanguageProcessing().execute(data, {})

    assert isinstance(doc, Document)
    assert doc.num_words == 9
    assert doc.num_tokens == 9
    assert len(doc.sentences) == 1
    assert doc.lang == 'en'
