# -*- coding: utf-8 -*-

"""
The :mod:`src.multilingual-pos-tagger` implements a multilingual module that annotate words with POS tags (using spaCy).
It tags words and punctuation markers in transcriptions.

Tool parameters
----------
corpus_path: path to the folder containing CLEANED transcriptions (MUST contain only transcription files)
language_code: language code that represents the language in which we wanna tag words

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


import os
import sys
import spacy

import constants
import log_config

# Spacy Models (Supports Chinese, Danish, Dutch, English, French, German, Greek, Italian, 
# Japanese, Lithuanian, Norwegian Bokmål, Polish, Portuguese, Romanian & Spanish)
# https://spacy.io/usage/models for mor info

logger = log_config.setup_logger()
# CONSTANTS
TAGGED_DIALOG_OUTPUT_PATH = constants.TAGGED_DIALOG_OUTPUT_PATH

def start_pos_tagging(corpus_path, language_code):

    if not os.path.isdir(corpus_path):
        logger.info('Given corpus path is not a directory')
        sys.exit(1)
    if not os.path.exists(corpus_path):
        logger.info('Given corpus path doesn\t exist.')
        sys.exit(1)
    if not language_code:
        logger.info('Missing language code.')
        sys.exit(1)

    if language_code == 'fr':
        spacy_model = spacy.load("fr_core_news_sm")
    elif language_code == 'es':
        spacy_model = spacy.load("es_core_news_sm")
    else:
        spacy_model = spacy.load("en_core_web_sm")

    process_corpus(corpus_path, spacy_model)

    logger.info('-------------------')
    logger.info('POS tagging task done.')

def process_corpus(corpus_path, spacy_model):
    """
    This is the main function that processes given corpus to tag it. It iterates thru every transcriptions and tag them.
    Finally, it converts some tag to there universal form (e.g.: VBG --> VERB)

    Parameters
    ----------
    corpus_path: path to a folder containing all transcriptions
    spacy_model: spaCy model used for POS tagging
    """

    if not os.path.exists(TAGGED_DIALOG_OUTPUT_PATH):
        os.makedirs(TAGGED_DIALOG_OUTPUT_PATH)
    
    for file in os.listdir(corpus_path):
        file_name = os.fsdecode(file)

        # To make sure we don't process hidden files
        if not file_name.startswith("."):
            file_path = os.path.join(corpus_path, file_name)
            output_file_path = os.path.join(TAGGED_DIALOG_OUTPUT_PATH, file_name)

            input_file = open(file_path, "r", encoding='ISO-8859-1')
            doc = spacy_model(input_file.read())
                
            with open(output_file_path, 'w') as output_file:
                for token in doc:
                        output_file.write(token.text + " " + token.lemma_ + " " + token.pos_ + "\n")

