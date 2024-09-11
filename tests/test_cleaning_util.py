import usagefeatureextraction.utils.cleaning_util as script
import os

'''
Ce fichier de test couvre les fonctions présentes dans src/utils/cleaning_util.py
'''


#Tester que les pauses soient retirées de la transcription.
def test_remove_pauses():
    dialog = ("I (.) see a cookie jar. It is in the (..) cupboard. "
              "The boy is trying to (...) get it. He (....) might fall.")
    response, nb_pause = script.remove_pauses(dialog)
    assert response == "I see a cookie jar. It is in the cupboard. The boy is trying to get it. He might fall."
    assert nb_pause['nbPausesTotal'] == 4
    assert nb_pause['nbPausesShort'] == 1
    assert nb_pause['nbPausesMedium'] == 1
    assert nb_pause['nbPausesLong'] == 1
    assert nb_pause['nbPausesOther'] == 1


#Tester que les parenthèses soient retirées de la transcription.
def test_remove_parentheses():
    dialog = "This should remove the (parenthesis)."
    response = script.remove_parentheses(dialog)
    assert response == "This should remove the parenthesis."


#Tester que les interjections soient retirées lorsqu'un fichier d'interjections existe.
def test_remove_interjections_with_path():
    path = os.path.join("test_utils", "en", "interjections.cfg")
    dialog = "mhm there is a woman uh in the kitchen."
    response, nb_interjections = script.remove_interjections(dialog, path)
    assert response == "There is a woman in the kitchen."
    assert nb_interjections == 2


#Tester que le pipeline continue sans erreur lorsqu'on arrive a l'étape de retirer les interjections
# mais qu'aucun fichier d'interjections n'existe.
def test_remove_interjections_no_path():
    dialog = "mhm there is a woman uh in the kitchen."
    response, nb_interjections = script.remove_interjections(dialog, None)
    assert response == "mhm there is a woman uh in the kitchen."
    assert nb_interjections == 0


#Tester que les expressions soient retirées lorsqu'un fichier d'expression existe.
def test_remove_expressions_with_path():
    path = os.path.join("test_utils", "en", "expressions.cfg")
    dialog = "sigh I see a woman throat by the sink hmhmm."
    response, nb_expressions = script.remove_expressions(dialog, path)
    assert response == "I see a woman by the sink."
    assert nb_expressions == 3


#Tester que le pipeline continue sans erreur lorsqu'on arrive a l'étape de retirer les expressions
# mais qu'aucun fichier d'expression n'existe.
def test_remove_expressions_no_path():
    dialog = "sigh I see a woman throat by the sink hmhmm."
    response, nb_expressions = script.remove_expressions(dialog, None)
    assert response == "sigh I see a woman throat by the sink hmhmm."
    assert nb_expressions == 0


#Tester que les mots incomplets soient retirés de la transcription.
def test_incomplete_words():
    dialog = "Two kids are on a &ben getting &+coo."
    response, nb_incomplete_words, nb_incomplete_phrases = script.remove_incomplete_words_and_phrases(dialog)
    assert response == "Two kids are on a getting."
    assert nb_incomplete_words == 2
    assert nb_incomplete_phrases == 0


##Tester que les phrases incomplètes soient retirées de la transcription.
def test_incomplete_phrases():
    dialog = "Two kids are on a bench getting ..."
    response, nb_incomplete_words, nb_incomplete_phrases = script.remove_incomplete_words_and_phrases(dialog)
    assert response == "Two kids are on a bench getting."
    assert nb_incomplete_words == 0
    assert nb_incomplete_phrases == 1


#Tester que les erreurs causées par des mots multiples soient retirées de la transcription.
def test_remove_errors_multiple_words():
    dialog = "It was <de composed> [: decomposed]"
    response, no_errors = script.remove_errors(dialog)
    assert response == "It was decomposed."
    assert no_errors == 1


#Tester que les erreurs causées par des mots simples soient retirées de la transcription.
def test_remove_errors_single_words():
    dialog = "He had two mouses [: mice]"
    response, nb_errors = script.remove_errors(dialog)
    assert response == "He had two mice."
    assert nb_errors == 1

#Tester que les répétitions de plusieurs mots soient retirées de la transcription.
def test_remove_repetitions_multiple_words():
    dialog = "<I wanted> [/] I wanted to invite Margie"
    response, nb_repetitions = script.remove_repetitions(dialog)
    assert response == "I wanted to invite Margie."
    assert nb_repetitions == 1


#Tester que les répétitions de mots soient retirées de la transcription CHILDES.
def test_remove_repetitions_single_word():
    dialog = "I [/] I wanted to invite Margie"
    response, nb_repetitions = script.remove_repetitions(dialog)
    assert response == "I wanted to invite Margie."
    assert nb_repetitions == 1


#Tester que les répétitions de mots soient retirées de la transcription non CHILDES.
def test_remove_repetitions_single_word_text_file():
    dialog = "I, I wanted to invite Margie"
    response, nb_repetitions = script.remove_repetitions(dialog)
    assert response == "I wanted to invite Margie."
    assert nb_repetitions == 1


#Ce test s'assure que le code ne compte pas une simple virgule comme une repetition.
def test_remove_repetition_marker_no_double():
    dialog = "I, wanted to invite Margie"
    response, nb_repetitions = script.remove_repetitions(dialog)
    assert response == "I, wanted to invite Margie."
    assert nb_repetitions == 0


#Tester que les répétitions de mots soient retirées de la transcription.
def test_remove_retracing_multiple_words():
    dialog = "<I wanted> [//] I thought I wanted to invite Margie."
    response, nb_retracing = script.remove_retracings(dialog)
    assert response == "I thought I wanted to invite Margie."
    assert nb_retracing == 1


#Tester que les retracages de mots simples soient retirés de la transcription.
def test_remove_retracing_single_word():
    dialog = "We [//] I thought I wanted to invite Margie."
    response, nb_retracing = script.remove_retracings(dialog)
    assert response == "I thought I wanted to invite Margie."
    assert nb_retracing == 1


#Tester que les marqueurs et symboles soient retirés de la transcription.
def test_remove_markers_and_symbols():
    dialog = "A full sentence with symbols @$%^!?.  58200_59463"
    response = script.remove_markers_and_symbols(dialog)
    assert response == "A full sentence with symbols!?"


#Tester que les marqueurs et symboles soient retirés de la transcription lorsqu'elle est en francais.
def test_remove_markers_and_symbols_french():
    dialog = "0une phrase en francais."
    response = script.remove_markers_and_symbols(dialog)
    assert response == "Une phrase en francais."


#Tester que la phrase soit normalisée, soit sans espace et avec la bonne ponctuation.
def test_normalize_sentence():
    dialog1 = "  devrait-on normaliser   cette phrase cet après_midi ?"
    dialog2 = " we did normalize  the sentence "
    dialog3 = "yay  !"
    response1 = script.normalize_sentence(dialog1)
    response2 = script.normalize_sentence(dialog2)
    response3 = script.normalize_sentence(dialog3)
    assert response1 == "Devrait-on normaliser cette phrase cet après midi?"
    assert response2 == "We did normalize the sentence."
    assert response3 == "Yay!"


#Tester que les synonymes soient retirés de la transcription.
def test_reduce_synonyms():
    path = os.path.join("test_utils", "en", "synonyms.json")
    dialog = "The mom or the girl-friend is in the kitchen."
    response, nb_synonyms = script.reduce_synonyms(dialog, path)
    assert response == "The woman or the girlfriend is in the kitchen."
    assert nb_synonyms == 2
