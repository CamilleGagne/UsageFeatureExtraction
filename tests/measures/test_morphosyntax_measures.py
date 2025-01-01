from stanza import Pipeline

import usagefeatureextraction.measures.morphosyntax as morphosyntax

nlp_en = Pipeline(lang='en', processors='tokenize,pos', download_method=None)


# ============ TESTS POSTAGGING ============
def test_calculate_pos_distribution():
    document = nlp_en("This is an very good example to use in testing.")
    measures = morphosyntax.Distribution._calculate_pos_distribution(document)
    expected_keys = ["PRON_ratio", "AUX_ratio", "DET_ratio", "ADV_ratio", "ADJ_ratio", "NOUN_ratio", "PART_ratio",
                     "VERB_ratio", "ADP_ratio", "PUNCT_ratio", "PRON_freq", "AUX_freq", "DET_freq", "ADV_freq",
                     "ADJ_freq", "NOUN_freq", "PART_freq", "VERB_freq", "ADP_freq", "PUNCT_freq"]


    assert all(value == 1 for key, value in measures.items() if key != "NOUN_freq" and "_ratio" not in key)
    assert measures["NOUN_freq"] == 2
    assert all(value == 0.091 for key, value in measures.items() if key != "NOUN_ratio" and "_freq" not in key)
    assert measures["NOUN_ratio"] == 0.182
    assert all(key in measures for key in expected_keys)
