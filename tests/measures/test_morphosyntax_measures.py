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


class TestSyntacticdictionary:
    def test_make_syntactic_dict(self):
        session = th.make_session_object(["These girls and those boys were late for class."], {'en'})
        data = nlp.Constituents().execute(session, {'lang': 'en'})

        syntactic_dict = morphosyntax.SyntacticDictionary._make_syntactic_dict(data)

        assert syntactic_dict is not None
        assert 'S' in syntactic_dict['Root']
        assert 'NP' in syntactic_dict['Root']['S']
        assert 'NP' in syntactic_dict['Root']['S']['NP']
        assert syntactic_dict['Root']['S']['NP']['NP']["count"] == 2
        assert 'VP' in syntactic_dict['Root']['S']
        assert 'ADJP' in syntactic_dict['Root']['S']['VP']
        assert 'PP' in syntactic_dict['Root']['S']['VP']['ADJP']
        assert 'NP' in syntactic_dict['Root']['S']['VP']['ADJP']['PP']
        assert all(value['count'] is not None for key, value in syntactic_dict.items() if key != 'Root')


    def test_get_syntactic_dict_complex_sentence(self):
        session = th.make_session_object(["He believed that he was late, but when did he look at the time?"], {'en'})
        data = nlp.Constituents().execute(session, {'lang': 'en'})

        syntactic_dict = morphosyntax.SyntacticDictionary._make_syntactic_dict(data)

        assert syntactic_dict is not None
        assert 'S' in syntactic_dict['Root']['S']
        assert len(syntactic_dict['Root']['S']['S']) == 3
        assert 'SBARQ' in syntactic_dict['Root']['S']
        assert len(syntactic_dict['Root']['S']['SBARQ']) == 3
        assert 'ADJP' in syntactic_dict['Root']['S']['S']['VP']['SBAR']['S']['VP']

    def test_get_syntactic_dict_multiple_sentence(self):
        session = th.make_session_object(["She was late for class.", "He was also late for class.", "They missed the morning."], {'en'})
        data = nlp.Constituents().execute(session, {'lang': 'en'})

        syntactic_dict = morphosyntax.SyntacticDictionary._make_syntactic_dict(data)

        assert syntactic_dict is not None
        assert syntactic_dict['Root']['count'] == 3
        assert syntactic_dict['Root']['S']['count'] == 3


    def test_get_key_count(self):
        session = th.make_session_object(["These girls and those boys were late for class."], {'en'})
        data = nlp.Constituents().execute(session, {'lang': 'en'})

        syntactic_dict = morphosyntax.SyntacticDictionary(data)

        assert syntactic_dict.counter is not None
        assert syntactic_dict.counter['Root'] == 1
        assert syntactic_dict.counter['S'] == 1
        assert syntactic_dict.counter['NP'] == 3
        assert syntactic_dict.counter['VP'] == 1
        assert syntactic_dict.counter['ADJP'] == 1
        assert syntactic_dict.counter['PP'] == 1


class TestComplexity:
    def test_get_complexity(self):
        session = th.make_session_object(["These girls and those boys were late for class.","They thought they were going to miss the whole period."], {'en'})
        data = nlp.Constituents().execute(session, {'lang': 'en'})

        measures = morphosyntax.Complexity.calculate(self, data, {})

        assert measures is not None