from stanza import Pipeline
from noisy_speech_eval import Session

import usagefeatureextraction.measures.morphosyntax as morphosyntax
import usagefeatureextraction.transformations.nlp as nlp
import tests.test_helpers as th

nlp_en = Pipeline(lang='en', processors='tokenize,pos', download_method=None)


class TestPostagging:
    def test_calculate_pos_distribution(self):
        session = th.make_session_object(["This is a very good example to use in testing."], {'en'})
        data = nlp.NlpProcessing().execute(session, {'lang': 'en', "postagging_corrections": True},"tokenize, pos")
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


class TestSyntacticDictionary:
    session = th.make_session_object(["These girls and those boys were late for class."], {'en'})
    data = nlp.NlpProcessing().execute(session, {'lang': 'en'}, "tokenize, pos, constituency")

    def test_make_syntactic_dict(self):
        syntactic_dict = morphosyntax.SyntacticDictionary._make_syntactic_dict(self.data)

        assert syntactic_dict is not None
        assert 'S' in syntactic_dict['Root']
        assert 'NP' in syntactic_dict['Root']['S']
        assert 'nb_words' not in syntactic_dict['Root']['S']
        assert 'NP' in syntactic_dict['Root']['S']['NP']
        assert syntactic_dict['Root']['S']['NP']["count"] == 1
        assert syntactic_dict['Root']['S']['NP']['NP']["count"] == 2
        assert syntactic_dict['Root']['S']['NP']['NP']["nb_words"] == 4
        assert 'VP' in syntactic_dict['Root']['S']
        assert syntactic_dict['Root']['S']['VP']["nb_words"] == 1
        assert 'ADJP' in syntactic_dict['Root']['S']['VP']
        assert syntactic_dict['Root']['S']['VP']['ADJP']["nb_words"] == 1
        assert 'PP' in syntactic_dict['Root']['S']['VP']['ADJP']
        assert syntactic_dict['Root']['S']['VP']['ADJP']['PP']["nb_words"] == 1
        assert 'NP' in syntactic_dict['Root']['S']['VP']['ADJP']['PP']
        assert syntactic_dict['Root']['S']['VP']['ADJP']['PP']['NP']["nb_words"] == 1
        assert all(value['count'] is not None for key, value in syntactic_dict.items() if key != 'Root')

    def test_get_syntactic_dict_complex_sentence(self):
        session = th.make_session_object(["He believed that he was late, but when did he look at the time?"], {'en'})
        data = nlp.NlpProcessing().execute(session, {'lang': 'en'}, "tokenize, pos, constituency")

        syntactic_dict = morphosyntax.SyntacticDictionary._make_syntactic_dict(data)

        assert syntactic_dict is not None
        assert 'S' in syntactic_dict['Root']['S']
        assert len(syntactic_dict['Root']['S']['S']) == 3
        assert 'SBARQ' in syntactic_dict['Root']['S']
        assert len(syntactic_dict['Root']['S']['SBARQ']) == 3
        assert 'ADJP' in syntactic_dict['Root']['S']['S']['VP']['SBAR']['S']['VP']

    def test_get_syntactic_dict_multiple_sentence(self):
        session = th.make_session_object(
            ["She was late for class.", "He was also late for class.", "They missed the morning."], {'en'})
        data = nlp.NlpProcessing().execute(session, {'lang': 'en'}, "tokenize, pos, constituency")

        syntactic_dict = morphosyntax.SyntacticDictionary._make_syntactic_dict(data)

        assert syntactic_dict is not None
        assert syntactic_dict['Root']['count'] == 3
        assert syntactic_dict['Root']['S']['count'] == 3

    def test_get_key_count(self):
        syntactic_dict = morphosyntax.SyntacticDictionary(self.data)

        assert syntactic_dict.counter is not None
        assert all(v['nb_items'] is not None for k, v in syntactic_dict.counter.items())
        assert all(v['nb_items'] == 1 for k, v in syntactic_dict.counter.items() if k != 'NP')
        assert syntactic_dict.counter['NP']['nb_items'] == 4
        assert all(v['nb_words'] is not None for k, v in syntactic_dict.counter.items())
        assert syntactic_dict.counter['NP']['nb_words'] == 6
        assert syntactic_dict.counter['Root']['nb_words'] == 0
        assert syntactic_dict.counter['S']['nb_words'] == 0
        assert syntactic_dict.counter['VP']['nb_words'] == 1
        assert syntactic_dict.counter['ADJP']['nb_words'] == 1
        assert syntactic_dict.counter['PP']['nb_words'] == 1


class TestSyntacticComplexity:
    session = th.make_session_object(["These girls and those boys were late for class."], {'en'})
    data = nlp.NlpProcessing().execute(session, {'lang': 'en'}, "tokenize,mwt,pos,lemma,depparse,constituency")
    syntactic_dict = morphosyntax.SyntacticDictionary(data)

    def test_calculate_syntactic(self):
        measures = morphosyntax.SyntacticComplexity().calculate(self.session, {'lang': 'en'})

        assert measures is not None
        assert len(measures) == 16

    def test_calculate_mean_syntactic_density(self):
        counter = self.syntactic_dict.counter
        mean_density = morphosyntax.SyntacticComplexity._calculate_mean_syntactic_density(counter)

        assert mean_density is not None
        assert all(v == 1.0 for k, v in mean_density.items() if k in ["VP", "PP", "ADJP"])
        assert all(v == 0.0 for k, v in mean_density.items() if k in ["Root", "S"])
        assert mean_density['mean_syntactic_density_NP'] == 1.5

    def test_calculate_phrase_type_ratios(self):
        counter = self.syntactic_dict.counter
        word_count = self.session.count_words()
        phrase_ratio = morphosyntax.SyntacticComplexity._calculate_phrase_type_ratios(counter, word_count)

        assert phrase_ratio is not None
        assert all(v == 0.111 for k, v in phrase_ratio.items() if k != 'NP_syntactic_ratio')
        assert phrase_ratio['NP_syntactic_ratio'] == 0.444

    def test_calculate_flux_weight(self):
        session = th.make_session_object(["US troops there clashed with guerillas in a fight that left one Iraqi dead."], {'en'})
        data = nlp.NlpProcessing().execute(session, {'lang': 'en'}, 'tokenize,mwt,pos,lemma,depparse')

        mean_flux_weight, max_flux_weight, flux_distribution = morphosyntax.SyntacticComplexity._calculate_flux_weight(data)

        assert mean_flux_weight == 1.154
        assert max_flux_weight == 2
        assert len(flux_distribution) == 2
        assert flux_distribution["flux_weight_1"] == 11
        assert flux_distribution["flux_weight_2"] == 2


        