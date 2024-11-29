from stanza import Pipeline
import usagefeatureextraction.measures.morphosyntax as morphosyntax



# ============ TESTS POSTAGGING ============
def test_calculate_pos_distribution():
    nlp = Pipeline(lang='en')
    document = nlp("This is an very good example to use in testing.")
    upos_freq, upos_ratio = morphosyntax.Postagging._calculate_pos_distribution(document)
    expected_keys = ["PRON", "AUX", "DET", "ADV", "ADJ", "NOUN", "PART", "VERB", "ADP", "PUNCT"]

    assert all(value == 1 for key, value in upos_freq.items() if key != "NOUN")
    assert upos_freq["NOUN"] == 2
    assert all(value == 0.091 for key, value in upos_ratio.items() if key != "NOUN")
    assert upos_ratio["NOUN"] == 0.182
    assert all(key in upos_freq for key in expected_keys)
    assert all(key in upos_ratio for key in expected_keys)


def test_adjust_pos_tags():
    nlp = Pipeline(lang='en')
    document = nlp("The woman's singing on the way home. They're walking that way throat.")

    adj_document = morphosyntax.Postagging._adjust_pos_tags(document, {'lang': 'en'})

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
