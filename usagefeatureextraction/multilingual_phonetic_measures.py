# -*- coding: utf-8 -*-

"""
The :mod:`src.multilingual-phonetic-measures` implements a multilingual tool that calculates phonetic metrics from audio signals.
It calculates the first 13 MFCCs (Mel-frequency cepstral coefficients) and extracts the mean, skewness, kurtosis and variance of those.
Those measures are widely used in the litterature of cognitive impairment as it contains valuable information about a patients current health.
It is mainly used to add more information when comes to modeling and analyzing progression of a disease in a cohort of patients.

Tool parameters
----------
audio_corpus_path: path to the folder containing audio files (.mp3 or .wav)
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


import os
import re
import sys
import numpy as np
import pandas as pd
import scipy.io.wavfile as wav
from pydub import AudioSegment
from python_speech_features import mfcc
from scipy.stats import kurtosis, skew

import constants, log_config
from usagefeatureextraction.utils.corpus_util import extract_participant_info
from usagefeatureextraction.utils.data_util import export_dataframe

logger = log_config.setup_logger()
# Constants

PHONETIC_FEATURES_EXPORT_PATH = constants.PHONETIC_FEATURES_EXPORT_PATH
PHONETIC_FEATURES = constants.PHONETIC_FEATURES
# MFCC parameters               
WINLEN = 0.025
NFFT = 1200

def start_phon_measures(audio_corpus_path, features_output_path):

    if not os.path.isdir(audio_corpus_path):
        logger.error("Given audio corpus path is not a directory")
        sys.exit(1)
    if not os.path.exists(audio_corpus_path):
        logger.error("Given audio corpus path doesn't exist.")
        sys.exit(1)

    phonetic_matrix = process_corpus(audio_corpus_path)
    df_phonetic_results = pd.DataFrame(phonetic_matrix, columns=PHONETIC_FEATURES)
    print_results(df_phonetic_results)

    output_path = features_output_path if features_output_path else PHONETIC_FEATURES_EXPORT_PATH
    export_dataframe(df_phonetic_results, output_path)

def process_corpus(audio_corpus_path):
    """
    This is the main function that processes given audio corpus to calculate phonetic measures. (13 first MFCCs)

    Parameters
    ----------
    audio_corpus_path: path to a folder containing all audios (.mp3 or .wav)

    Returns
    ----------
    phonetics_matrix: array of phonetic metrics of the 13 first MFCCs (mean, skewness, kurtosis and variance)
    """

    phonetics_matrix = []
    # TODO: Eventuellement ajouter une fonctionalite pour seulement extraire texte dans non identifier
    category = ['control', 'dementia', 'nonidentifier']

    for c in category:
        audio_dir = os.path.join(audio_corpus_path, c, 'audios')
        if os.path.exists(audio_dir):
            for file in os.listdir(audio_dir):
                file_name = os.fsdecode(file)

                if not file_name.startswith("."):
                    file_path = os.path.join(audio_dir, file_name)

                    # If file is mp3, convert to wav
                    if file_name.lower().endswith(".mp3"):
                        try:
                            song = AudioSegment.from_mp3(file_path)
                            song = song[: 30 * 1000 ]
                            song.export(file_path[:-3] + "wav", format="wav")
                            pattern = re.compile(file_path, re.IGNORECASE)
                            pattern.sub(".mp3", ".wav")
                        except Exception as e:
                            logger.error(str(e))

                    participant_info = extract_participant_info(file_name)

                    # To make sure it doesn't process a file other than .wav format
                    if file_path.lower().endswith(".wav"):
                        phonetics = estimate_phonetics(file_path)
                        phonetics_matrix.append(np.concatenate([[participant_info["idParticipant"]],
                                                                [participant_info["interviewNumber"]],
                                                                np.mean(phonetics, axis=0),
                                                                kurtosis(phonetics, axis=0),
                                                                skew(phonetics, axis=0),
                                                                np.var(phonetics, axis = 0),
                                                                [participant_info["status"]]]))

    return phonetics_matrix

def estimate_phonetics(dialog_audio_path):
    """
    This function estimates phonetic metrics of an audio. It uses the tool mfcc of the python_speech_features library.
    We hardcoded the number of cepstrum since in most of cases we only want the 13 first ones.

    Parameters
    ----------
    dialog_audio_path: path to a an audio file

    Returns
    ----------
    mfcc_features: 13 first mfcc measures
    """

    (rate, sig) = wav.read(dialog_audio_path)
    mfcc_features = mfcc(sig, rate, winlen=WINLEN, nfft=NFFT, numcep=13)
    return mfcc_features

def print_results(results):
    print("")
    print("PHONETIC MEASURES RESULTS (Average per transcription)")
    print("------------------------")
    print(results.drop('idParticipant', axis=1).drop('interviewNumber', axis=1).drop('status', axis=1).astype(float).mean())

