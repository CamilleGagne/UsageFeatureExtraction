# -*- coding: utf-8 -*-

"""
The :mod:`src.multilingual-linguistic-measures` implements a multilingual tool that calculates linguistic metrics from transcriptions.
Transcriptions must be tagged as it need the POS tags information for some metrics.
Here's a list of the calculated metrics:
- Text size
- Vocabulary size
- Hapax legomena
- Hapax dislegomena
- Brunet's W index
- Honoré's R statistics
- Type Token Ratio (TTR)
- Sichel's S
- Yule's K
- Entropy

Tool parameters
----------
corpus_path: path to the folder containing TAGGED transcriptions (MUST contain only transcription files)
features_output_path (optionnal): file path for the extracted measures in a .csv file (e.g.: out/pos-distribution-measures.csv
verbose (optionnal): for debugging purpose

This module is part of the work on a multilingual approach for extracting measures out of transcriptions and audios 
for evaluating and monitor patient's linguistic/phonetic functions.
"""

# Author: Frédéric Abiven <fredericabiveninfo@gmai.com>, 2020
#         Laboratoire d'ingénierie Cognitive et Sémantique (LiNCS)
#         http://lincs.etsmtl.ca
#         École de technologie supérieure (ÉTS)
#
# Free software: MIT license

import math
import os
import sys
import pandas as pd
from collections import Counter
from spellchecker import SpellChecker

import log_config, constants
from usagefeatureextraction.utils.corpus_util import (extract_tags, extract_participant_info)
from usagefeatureextraction.utils.data_util import export_dataframe
from usagefeatureextraction.utils.nlp_util import Tag

logger = log_config.setup_logger()
# Constants
LINGUISTIC_FEATURES_EXPORT_PATH = constants.LINGUISTIC_FEATURES_EXPORT_PATH
LINGUISTIC_FEATURES = constants.LINGUISTIC_FEATURES

# Create spell checker (Supports English, Spanish, German, French, and Portuguese)
spell = SpellChecker()

def start_ling_measures(corpus_path, features_output_path):
    if not os.path.isdir(corpus_path):
        logger.info("Given corpus path is not a directory")
        sys.exit(1)
    if not os.path.exists(corpus_path):
        logger.info("Given corpus path doesn't exist.")
        sys.exit(1)


    linguistic_matrix = process_corpus(corpus_path)
    df_linguistic_results = pd.DataFrame(linguistic_matrix, columns=LINGUISTIC_FEATURES)
    print_results(df_linguistic_results)

    output_path = features_output_path if features_output_path else LINGUISTIC_FEATURES_EXPORT_PATH
    export_dataframe(df_linguistic_results, output_path)

def process_corpus(corpus_path):
    """
    This is the main function that processes given transcriptions corpus to calculate linguistic measures.

    Parameters
    ----------
    corpus_path: path to a folder containing all TAGGED transcriptions.

    Returns
    ----------
    linguistics_matrix: array of linguistic metrics.
    """

    linguistics_matrix = []

    for file in os.listdir(corpus_path):
        file_name = os.fsdecode(file)
        
        # To make sure we don't process hidden files
        if not file_name.startswith("."):
            participant_info = extract_participant_info(file_name)
            file_path = os.path.join(corpus_path, file_name)
            cleaned_tags = extract_tags(file_path)

            linguistics_matrix.append((participant_info["idParticipant"],) 
                                        + (participant_info["interviewNumber"],)
                                        + estimate_linguistics(cleaned_tags) 
                                        + (participant_info["status"],))

    return linguistics_matrix

def estimate_linguistics(cleaned_tags):
    """
    This function estimates linguistic metrics of a transcription's POS tags. (Refer to the files documentation for information on those metrics)

    Parameters
    ----------
    cleaned_tags: POS tags to process

    Returns
    ----------
    linguistics_features: array of linguistic metrics for the given dialog
    """
    ## Hyper-Parameters
    # Used for Brunet's W Index (Brunet, 1978). 0.172 is the original value proposed by Brunet
    c = 0.172
    
    ## Initial states
    text_size = 0
    vocab_size = 0
    hapax_legomena = 0
    hapax_dislegomena = 0
    brunet_index = 0
    honore_r_statistics = 0
    ttr = 0
    sichel_s = 0
    yule_k = 0
    entropy = 0
    
    words = []
    lemmas = []
    
    for tag in cleaned_tags:
        if type(tag) is Tag and spell.known([tag.original]):
            ## TEXTSIZE
            text_size += 1
            
            words.append(tag.original)
            lemmas.append(tag.lemma)

    ## VOCAB SIZE : Number of different lemmas
    lemmas_counts = Counter(lemmas)
    vocab_size = len(lemmas_counts)
    
    ## LEMMAS
    for (lemma, count) in lemmas_counts.items():
        ## HAPAX LEGOMENA : Number of lemmas mentioned only once
        if count == 1: 
            hapax_legomena += 1 
        ## HAPAX DISLEGOMENA : Number of lemmas mentioned exactly twice
        if count == 2:
            hapax_dislegomena += 1
            
    ## BRUNET'S W INDEX
    if text_size > 0 and vocab_size > 0:
        brunet_index = text_size ** vocab_size ** (-c)
        
    ## HONORÉ'S R STATISTICS
    if text_size > 0 and vocab_size > 0 and (1 - (hapax_legomena / vocab_size) > 0):
        honore_r_statistics = (100 * math.log(text_size)) / (1 - (hapax_legomena / vocab_size))
         
    ## TYPE TOKEN RATION
    if vocab_size > 0:
        ttr = hapax_legomena / vocab_size
        
    ## SICHEL'S S
    if vocab_size > 0:
        sichel_s = hapax_dislegomena / vocab_size
  
    ## YULE'S CHARACTERISTIC K
    words_count = Counter(words)
    n = sum(words_count.values())
    n2 = sum([i ** 2 for i in words_count.values()])
    if n > 0:
        yule_k = 10000 * ((n2-n) / (n**2)) - (1 / n)
        
    ## ENTROPY
    if text_size > 0:
        entropy = -sum(count / text_size * math.log(count / text_size, 2) for count in words_count.values())

    return (text_size, vocab_size, hapax_legomena, hapax_dislegomena, brunet_index, honore_r_statistics, ttr, sichel_s, yule_k, entropy)
    
def print_results(results):
    print("")
    print("LINGUISTIC MEASURES RESULTS (Average per transcription)")
    print("------------------------")
    print(results.drop('idParticipant', axis=1).drop('interviewNumber', axis=1).drop('status', axis=1).mean())

