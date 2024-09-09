import usagefeatureextraction.multilingual_text_normalizer as script
import os

'''
Ce fichier de test couvre les fonctions présentes dans src/multilingual_text_normalizer.py
'''

synonym_path = os.path.join("test_utils", "en", "synonyms.json")
interjection_path = os.path.join("test_utils", "en", "interjections.cfg")
expression_path = os.path.join("test_utils", "en", "expressions.cfg")

#Tester que la fonction retourne les scores sttendus pour toutes les mesures
def test_process_corpus():
    results = script.process_corpus('test_data',synonym_path,interjection_path,expression_path)
    results = results[0]
    assert results['idParticipant'] == '001'
    assert results['interviewNumber'] == '0'
    assert results['nbIncWords'] == 5
    assert results['nbIncWordsRatio'] == 0.07352941176470588
    assert results['nbExpressions'] == 0
    assert results['nbExpressionsRatio'] == 0.0
    assert results['nbPausesTotal'] == 6
    assert results['nbPausesTotalRatio'] == 0.08823529411764706
    assert results['nbSynonyms'] == 1
    assert results['nbSynonymsRatio'] == 0.014705882352941176
    assert results['nbPausesShort'] == 3
    assert results['nbPausesShortRatio'] == 0.04411764705882353
    assert results['nbRetracings'] == 1
    assert results['nbRetracingsRatio'] == 0.014705882352941176
    assert results['nbPausesOther'] == 1
    assert results['nbPausesOtherRatio'] == 0.014705882352941176
    assert results['nbIncPhrases'] == 0
    assert results['nbIncPhrasesRatio'] == 0.0
    assert results['nbPausesLong'] == 0
    assert results['nbPausesLongRatio'] == 0.0
    assert results['nbErrors'] == 0
    assert results['nbErrorsRatio'] == 0.0
    assert results['nbInterjections'] == 2
    assert results['nbInterjectionsRatio'] == 0.029411764705882353
    assert results['nbRepetitions'] == 13
    assert results['nbRepetitionsRatio'] == 0.19117647058823528
    assert results['nbPausesMedium'] == 2
    assert results['nbPausesMediumRatio'] == 0.029411764705882353
    assert results['totalWordCount'] == 68
    assert results['status'] =='Nonidentifier'

#Tester que la fonction retourne les scores attendus pour les mesures, une version 'clean' du dialogue ainsi qu'une version sans synonyme.
def test_clean_transcription():
    transcript = [["(.) um (..) there's a boy . he’s standing on a stool [/] trying to reach the cookie jar . \x150_2593\x15", '', 1, '*PAR:'], ['he’s taking cookies &- the jar is almost empty &= there are just a few cookies left . \x150_2610\x15', '', 2, '*PAR:'], ['the lady (....) she’s washing dishes &+ her back is turned to the boy . \x150_2622\x15', '', 3, '*PAR:'], ['(.) the water in the sink is spilling over [//] the sink is full &- there’s water everywhere . \x150_2638\x15', '', 4, '*PAR:'], ['(..) the boy, he looks a bit unsteady &- he might fall off the stool . \x150_2652\x15', '', 5, '*PAR:'], ["(.) oh, and the cat is watching the scene &+ it's sitting near the sink . \x150_2665\x15", '', 6, '*PAR:']]

    results = script.clean_transcription(transcript,synonym_path,interjection_path,expression_path, True)

    cleaning_measures = results[0]
    clean_dialog = results[1]
    clean_dialog_syn = results[2]

    assert cleaning_measures == [{'nbPausesTotal': 2, 'nbPausesShort': 1, 'nbPausesMedium': 1, 'nbPausesLong': 0, 'nbPausesOther': 0, 'nbInterjections': 1, 'nbExpressions': 0, 'nbIncWords': 0, 'nbIncPhrases': 0, 'nbErrors': 0, 'nbRepetitions': 4, 'nbRetracings': 0, 'nbSynonyms': 0, 'totalWordCount': 10}, {'nbPausesTotal': 0, 'nbPausesShort': 0, 'nbPausesMedium': 0, 'nbPausesLong': 0, 'nbPausesOther': 0, 'nbInterjections': 0, 'nbExpressions': 0, 'nbIncWords': 1, 'nbIncPhrases': 0, 'nbErrors': 0, 'nbRepetitions': 2, 'nbRetracings': 0, 'nbSynonyms': 0, 'totalWordCount': 13}, {'nbPausesTotal': 1, 'nbPausesShort': 0, 'nbPausesMedium': 0, 'nbPausesLong': 0, 'nbPausesOther': 1, 'nbInterjections': 0, 'nbExpressions': 0, 'nbIncWords': 1, 'nbIncPhrases': 0, 'nbErrors': 0, 'nbRepetitions': 2, 'nbRetracings': 0, 'nbSynonyms': 1, 'totalWordCount': 10}, {'nbPausesTotal': 1, 'nbPausesShort': 1, 'nbPausesMedium': 0, 'nbPausesLong': 0, 'nbPausesOther': 0, 'nbInterjections': 0, 'nbExpressions': 0, 'nbIncWords': 1, 'nbIncPhrases': 0, 'nbErrors': 0, 'nbRepetitions': 2, 'nbRetracings': 1, 'nbSynonyms': 0, 'totalWordCount': 12}, {'nbPausesTotal': 1, 'nbPausesShort': 0, 'nbPausesMedium': 1, 'nbPausesLong': 0, 'nbPausesOther': 0, 'nbInterjections': 0, 'nbExpressions': 0, 'nbIncWords': 1, 'nbIncPhrases': 0, 'nbErrors': 0, 'nbRepetitions': 1, 'nbRetracings': 0, 'nbSynonyms': 0, 'totalWordCount': 12}, {'nbPausesTotal': 1, 'nbPausesShort': 1, 'nbPausesMedium': 0, 'nbPausesLong': 0, 'nbPausesOther': 0, 'nbInterjections': 1, 'nbExpressions': 0, 'nbIncWords': 1, 'nbIncPhrases': 0, 'nbErrors': 0, 'nbRepetitions': 2, 'nbRetracings': 0, 'nbSynonyms': 0, 'totalWordCount': 11}]
    assert clean_dialog == ("There's a boy. he’s standing on a trying to reach the cookie jar.\n"
                             'He’s taking cookies the jar is almost empty there are just a few cookies '
                             'left.\n'
                             'The lady she’s washing dishes her back is turned to the boy.\n'
                             'The water in the sink is spilling the sink is full there’s water '
                             'everywhere.\n'
                             'The boy, he looks a bit unsteady he might fall off the stool.\n'
                             "And the cat is watching the scene it's sitting near the sink.\n")
    assert clean_dialog_syn == ("There's a boy. he’s standing on a trying to reach the cookie jar.\n"
                                 'He’s taking cookies the jar is almost empty there are just a few cookies '
                                 'left.\n'
                                 'The woman she’s washing dishes her back is turned to the boy.\n'
                                 'The water in the sink is spilling the sink is full there’s water '
                                 'everywhere.\n'
                                 'The boy, he looks a bit unsteady he might fall off the stool.\n'
                                 "And the cat is watching the scene it's sitting near the sink.\n")

#TODO: ajouter des test pour la fonction start_normalizer()