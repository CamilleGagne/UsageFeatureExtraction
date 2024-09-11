# -*- coding: utf-8 -*-

"""
The :mod:`src.multilingual-text-normalizer` implements a multilingual pipeline architecture of cleaning and normalizing transcriptions.
It removes discursive markers that were previously annotated by a human or in an automatic process.
The definition of those markers can be found in the README.md.
Finally, measures of the extraction of those markers and cleaning/normalizing task (frequencies and ratios) are exported to a csv file
for evaluation and monitoring purpose.

For the moment, .txt and .chat files are supported. Here are the expected format:
--.txt file--: Participant's dialog ONLY in a simple text written format.
--.cha file--: Participant's and interviewer's dialog (two-speaker dialog) with or without dialog information.
n.b. more format can be supported as it is an iterative work

Tool parameters
----------
corpus_path: path to the folder containing transcriptions (MUST contain only transcription files)
synonym_conf_path (optionnal): file path of the synonym reducing task configuration file (refer to README.md for more info)
interjections_conf_path (optionnal): file path of the interjections extraction task configuration file (refer to README.md for more info)
expressions_conf_path (optionnal): file path of the expressions extraction task configuration file (refer to README.md for more info)
features_output_path (optionnal): file path for the extracted measures in a .csv file (e.g.: out/extracted-measures.csv)
verbose (optionnal): for debugging purpose

This module is part of the work on a multilingual approach for extracting measures out of transcriptions and audios 
for evaluating and monitor patient's linguistic/phonetic functions.
"""

# Author: Frédéric Abiven <fredericabiveninfo@gmai.com>, 2020
#         Laura Hernandez-Dominguez <laura.hzdz@gmail.com>, 2018
#         Laboratoire d'ingénierie Cognitive et Sémantique (LiNCS)
#         http://lincs.etsmtl.ca
#         École de technologie supérieure (ÉTS)
#
# Free software: MIT license

import sys
from collections import defaultdict

import constants
import log_config
from usagefeatureextraction.utils.corpus_util import (extract_participant_info,
                                                      extract_transcript_lines,
                                                      extract_participant_dialogs)
from usagefeatureextraction.utils.data_util import export_dataframe, save_dialog_in_file
from usagefeatureextraction.utils.cleaning_util import *

import pandas as pd

logger = log_config.setup_logger()
## CONSTANTS ##
CLEANED_DIALOG_PATH = constants.CLEANED_DIALOG_PATH
CLEANED_DIALOG_SYN_PATH = constants.CLEANED_DIALOG_SYN_PATH
MARKERS_DISTRIBUTION_PATH = constants.MARKERS_DISTRIBUTION_PATH


def start_normalizer(paths):
    logger.info('Start Normalizer')
    try:
        logger.info('Starting multilingual_text_normalizer.py')
        if not os.path.isdir(paths['corpus']):
            logger.debug('Given corpus path is not a directory')
            sys.exit(1)
        if not os.path.exists(paths['corpus']):
            logger.debug('Given corpus path does not exist.')
            sys.exit(1)
        if paths['interjections'] and not os.path.exists(paths['interjections']):
            logger.debug('Given interjections config file path does not exist.')
            sys.exit(1)
        if paths['expressions'] and not os.path.exists(paths['expressions']):
            logger.debug('Given expressions config file path does not exist.')
            sys.exit(1)


        cleaning_results = process_corpus(paths['corpus'], paths['synonymes'],
                                          paths['interjections'], paths['expressions'])

        df_cleaning_results = pd.DataFrame(cleaning_results)
        print_results(df_cleaning_results)


        output_path = paths['output'] if paths['output'] else MARKERS_DISTRIBUTION_PATH
        export_dataframe(df_cleaning_results, output_path)

    except Exception as e:
        logger.debug(str(e))


def process_corpus(corpus_path, synonyms_conf_path=None, interjections_conf_path=None, expressions_conf_path=None):
    """
    This is the main function that processes given corpus to normalize it and clean it. It iterates thru every transcriptions and clean them while
    extracting cleaning/normalizing measures as FREQUENCIES and RATIOS which can be use for evaluating participant's dialogs.

    Parameters
    ----------
    corpus_path: path to a folder containing all transcriptions
    synonyms_conf_path: path to a configuration file for synonym reducing task (refer to README.md for more info)
    interjections_conf_path: path to a configuration file for interjection extraction task (refer to README.md for more info)
    expressions_conf_path: path to a configuration file for expression extraction task (refer to README.md for more info)

    Returns
    -------
    cleaning results: a list of all cleaning/normalizing measures extracted during this process
    """
    cleaning_results = []
    #TODO: Eventuellement ajouter une fonctionalite pour seulement extraire texte dans non identifier
    category = ['control', 'dementia','nonidentifier']

    for c in category:
        transcript_dir = os.path.join(corpus_path, c, 'transcripts')
        if os.path.exists(transcript_dir):

            # We iterate thru all files in corpus (all transcriptions)
            for file in os.listdir(transcript_dir):
                file_name = os.fsdecode(file)
                is_chat_file = file_name.endswith(".cha")
                is_txt_file = file_name.endswith(".txt")
                participant_dialog = {}
                results = defaultdict(int)


                # To make sure we don't process hidden files   # For now, text files and chat files are supported
                if not file_name.startswith(".") and is_txt_file or is_chat_file:
                    transcript_lines = extract_transcript_lines(os.path.join(transcript_dir, file_name), is_chat_file)
                    participant_info = extract_participant_info(file_name)

                    # Chat files normaly contain a two speaker dialog which has to be extracted separatly
                    if is_chat_file:
                        participant_dialog = extract_participant_dialogs(transcript_lines, '*PAR:')
                    # In the case of a text file, there's no dialog information to extract nor a interviewer's dialog, only a participant's dialog.
                    elif is_txt_file:
                        participant_dialog = transcript_lines

                    cleaning_measures_par, clean_participant_dialog, clean_participant_dialog_syn = clean_transcription(participant_dialog,
                                                                                                                        synonyms_conf_path,
                                                                                                                        interjections_conf_path,
                                                                                                                        expressions_conf_path,
                                                                                                                        is_chat_file=is_chat_file)

                    #TODO: make temp file for those so we can keep using them but not store them
                    # Save the participant's cleaned dialogs with and without synonym reducing
                    file_path = CLEANED_DIALOG_PATH + \
                        re.sub(r'\.\w+$', ".txt", file_name)
                    save_dialog_in_file(clean_participant_dialog, file_path)

                    if synonyms_conf_path is not None:
                        file_path = CLEANED_DIALOG_SYN_PATH + \
                            re.sub(r'\.\w+$', ".txt", file_name)
                        save_dialog_in_file(clean_participant_dialog_syn, file_path)

                    # We then add the participant's ID, interview number and status (class) to our results
                    results["idParticipant"] = participant_info["idParticipant"]
                    results["interviewNumber"] = participant_info["interviewNumber"]
                    total_word_count = sum(
                        #TODO: make sure that count is always the same
                        transcript["totalWordCount"] for transcript in cleaning_measures_par)

                    #Si text a 10 lignes, il y a 10 mesures pour chaque valeur. Cette logique devrait etre dans une fonction separee
                    for measure in constants.CLEANING_MEASURES:
                        measure_value = sum(transcript[measure]
                                            for transcript in cleaning_measures_par)
                        results[measure] = measure_value
                        if total_word_count != 0:
                            results[measure + "Ratio"] = measure_value / total_word_count
                        else:
                            # Handle division by zero
                            results[measure + "Ratio"] = 0

                    results["totalWordCount"] = total_word_count
                    results["status"] = participant_info["status"]

                    cleaning_results.append(results)

    return cleaning_results


def clean_transcription(transcription, syn_conf_file=None, interjection_conf_file=None, expression_conf_file=None, is_chat_file=False):
    """
    This function cleans dialogs by extracting symbols, marking and words that reduces transcript's informative value.
    Note that all extracted values are considered as measures that will be exported as FREQUENCY and RATIO for evaluation purpose.

    Parameters
    ----------
    transcription: the transcription that will be cleaned
    synonyms_conf_path: path to a configuration file for synonym reducing task (refer to README.md for more info)
    interjections_conf_path: path to a configuration file for interjection extraction task (refer to README.md for more info)
    expressions_conf_path: path to a configuration file for expression extraction task (refer to README.md for more info)

    Returns
    -------
    cleaning_measures: array of frequencies of different markers found in the transcription
    complete_clean_dialog: cleaned transcription without synonym reducing
    complete_clean_dialog_syn: cleaned transcription with synonym reducing
    """
    complete_clean_dialog = ''
    complete_clean_dialog_syn = ''
    cleaning_measures = []
    nb_interjections, nb_expressions, nb_synonyms = 0, 0, 0

    for line in transcription:
        curr_cleaning_measures = {}

        # Chat file dialog contains morphological data in the dialog array so we just want the raw dialog
        if is_chat_file:
            clean = line[0]
        else:
            clean = line

        # Here we clean the dialogs in a pipeline of cleaning tasks (view README.md for more info)
        clean, nb_pauses = remove_pauses(clean)
        clean = remove_parentheses(clean)
        if interjection_conf_file is not None:
            clean, nb_interjections = remove_interjections(
                clean, interjection_conf_file)

        if expression_conf_file is not None and clean is not None:
            clean, nb_expressions = remove_expressions(
                clean, expression_conf_file)

        if clean is not None:
            clean, nb_incomplete_words, nb_incomplete_phrases = remove_incomplete_words_and_phrases(
                clean)
            clean, nb_errors = remove_errors(clean)
            clean, nb_repetitions = remove_repetitions(clean)
            clean, nb_retracing = remove_retracings(clean)
            clean = remove_markers_and_symbols(clean)

        # To make sure the transcription isn't empty
        if clean is not None:
            total_word_count = len(re.findall(r'(?:^|(?<= ))[a-zA-ZÀ-ÿ-,\']+(?= |$)', clean))
            clean = normalize_sentence(clean)
        else:
            continue

        complete_clean_dialog = complete_clean_dialog + clean + '\n'

        # WE ONLY APPLY SYNONYM REDUCING IF CONF FILE IS PROVIDED
        # We reduce synonyms based on synonym configuration file
        # Synonym reducing helps reduce the dialogs sparcity
        if syn_conf_file is not None:
            clean_syn, nb_synonyms = reduce_synonyms(clean, syn_conf_file)
            clean_syn = normalize_sentence(clean_syn)
            complete_clean_dialog_syn = complete_clean_dialog_syn + clean_syn + '\n'

        # This represents transcript's morphological taggig. Can be used for specific cases.
        # if is_chat_file:
        #     cleaning_measures['originalPosition'] = dialog[2]
        #     cleaning_measures['originalDialog'] = dialog[0]
        #     cleaning_measures['originalTagging'] = dialog[1]

        # Now we save all the cleaning measures extracted from the previous tasks as features for predictive modeling
        for pause_type, value in nb_pauses.items():
            curr_cleaning_measures[pause_type] = value
        curr_cleaning_measures['nbInterjections'] = nb_interjections
        curr_cleaning_measures['nbExpressions'] = nb_expressions
        curr_cleaning_measures['nbIncWords'] = nb_incomplete_words
        curr_cleaning_measures['nbIncPhrases'] = nb_incomplete_phrases
        curr_cleaning_measures['nbErrors'] = nb_errors
        curr_cleaning_measures['nbRepetitions'] = nb_repetitions
        curr_cleaning_measures['nbRetracings'] = nb_retracing
        curr_cleaning_measures['nbSynonyms'] = nb_synonyms
        curr_cleaning_measures['totalWordCount'] = total_word_count

        cleaning_measures.append(curr_cleaning_measures)

    #retrourne les donnees ligne par ligne
    return cleaning_measures, complete_clean_dialog, complete_clean_dialog_syn


def print_results(results):
    print("")
    print("CLEANING RESULTS (Average per transcription)")
    print("------------------------")
    print(results[[x for x in results if not x.endswith("Ratio")]]
          .drop('idParticipant', axis=1)
          .drop('interviewNumber', axis=1)
          .drop('status', axis=1)
          .mean())

