from stanza import Pipeline
import usagefeatureextraction.measures.morphosyntax as morphosyntax

nlp_en = Pipeline(lang='en', processors='tokenize,pos', download_method=None)

# ============ TESTS POSTAGGING ============
def test_calculate_pos_distribution():
    document = nlp_en("This is an very good example to use in testing.")
    upos_freq, upos_ratio = morphosyntax.Distribution._calculate_pos_distribution(document)
    expected_keys = ["PRON", "AUX", "DET", "ADV", "ADJ", "NOUN", "PART", "VERB", "ADP", "PUNCT"]

    assert all(value == 1 for key, value in upos_freq.items() if key != "NOUN")
    assert upos_freq["NOUN"] == 2
    assert all(value == 0.091 for key, value in upos_ratio.items() if key != "NOUN")
    assert upos_ratio["NOUN"] == 0.182
    assert all(key in upos_freq for key in expected_keys)
    assert all(key in upos_ratio for key in expected_keys)

