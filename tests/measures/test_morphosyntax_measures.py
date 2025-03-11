from stanza import Pipeline
from noisy_speech_eval import Session

import usagefeatureextraction.measures.morphosyntax as morphosyntax
import usagefeatureextraction.transformations.nlp as nlp
import tests.test_helpers as th

nlp_en = Pipeline(lang='en', processors='tokenize,pos', download_method=None)


class TestPostagging:
    def test_calculate_pos_distribution(self):
        session = th.make_session_object(["This is a very good example to use in testing."], {'en'})
        data = nlp.Postagging().execute(session, {'lang': 'en', "postagging_corrections": True})
        measures = morphosyntax.Distribution._calculate_pos_distribution(data)

        expected_keys = ["PRON_ratio", "AUX_ratio", "DET_ratio", "ADV_ratio", "ADJ_ratio", "NOUN_ratio", "PART_ratio",
                         "VERB_ratio", "ADP_ratio", "PUNCT_ratio", "PRON_freq", "AUX_freq", "DET_freq", "ADV_freq",
                         "ADJ_freq", "NOUN_freq", "PART_freq", "VERB_freq", "ADP_freq", "PUNCT_freq"]

        assert isinstance(data, Session)
        assert all(value == 1 for key, value in measures.items() if key != "NOUN_freq" and "_ratio" not in key)
        assert measures["NOUN_freq"] == 2
        assert all(value == 0.1 for key, value in measures.items() if key != "NOUN_ratio" and "_freq" not in key)
        assert measures["NOUN_ratio"] == 0.2
        assert all(key in measures for key in expected_keys)



