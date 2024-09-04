import os
#PATHS
DIRECTORY = os.path.dirname(os.path.abspath(__file__))
CLEANED_DIALOG_PATH = DIRECTORY + '/out/CleanedDialogs/Original/'
CLEANED_DIALOG_SYN_PATH = DIRECTORY + '/out/CleanedDialogs/SynonymReduced/'
MARKERS_DISTRIBUTION_PATH = DIRECTORY + '/out/ExtractedFeatures/discursive_markers_distribution.csv'
TAGGED_DIALOG_OUTPUT_PATH = DIRECTORY + '/out/TaggedDialogs/'
ADJUSTED_DIALOG_OUTPUT_PATH = DIRECTORY + '/out/TaggedDialogsAdjusted/'
POS_DISTRIBUTION_FEATURES_PATH = DIRECTORY + '/out/ExtractedFeatures/pos_distribution.csv'
LINGUISTIC_FEATURES_EXPORT_PATH = DIRECTORY + '/out/ExtractedFeatures/linguistic_features.csv'
PHONETIC_FEATURES_EXPORT_PATH = DIRECTORY + '/out/ExtractedFeatures/phonetic_features.csv'

#MULTILINGUAL_TEXT_NORMALIZER
CLEANING_MEASURES = ["nbPausesTotal", "nbPausesShort", "nbPausesMedium", "nbPausesLong",
                     "nbPausesOther", "nbExpressions", "nbInterjections", "nbIncWords",
                     "nbIncPhrases", "nbErrors", "nbRepetitions", "nbRetracings", "nbSynonyms"]

#MULTILINGUAL_LINGUISTIC_MEASURES
LINGUISTIC_FEATURES = ["idParticipant", "interviewNumber", "text_size", "vocab_size", "hapax_legomena", "hapax_dislegomena",
                "brunet_index", "honore_r_statistics", "ttr", "sichel_s", "yule_k", "entropy", "status"]

PHONETIC_FEATURES = ["idParticipant", "interviewNumber",
               "mean_1", "mean_2", "mean_3", "mean_4", "mean_5", "mean_6", "mean_7", "mean_8",
               "mean_9", "mean_10", "mean_11", "mean_12", "mean_13",
               "kurtosis_1", "kurtosis_2", "kurtosis_3", "kurtosis_4", "kurtosis_5", "kurtosis_6",
               "kurtosis_7", "kurtosis_8", "kurtosis_9", "kurtosis_10", "kurtosis_11", "kurtosis_12",
               "kurtosis_13",
               "skewness_1", "skewness_2", "skewness_3", "skewness_4", "skewness_5", "skewness_6",
               "skewness_7", "skewness_8", "skewness_9", "skewness_10", "skewness_11", "skewness_12",
               "skewness_13",
               "variance_1", "variance_2", "variance_3", "variance_4", "variance_5", "variance_6",
               "variance_7", "variance_8", "variance_9", "variance_10", "variance_11", "variance_12",
               "variance_13",
               "status"]