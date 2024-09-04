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

#MULTILINGUAL_TEXT_NORMALIZER
CLEANING_MEASURES = ["nbPausesTotal", "nbPausesShort", "nbPausesMedium", "nbPausesLong",
                     "nbPausesOther", "nbExpressions", "nbInterjections", "nbIncWords",
                     "nbIncPhrases", "nbErrors", "nbRepetitions", "nbRetracings", "nbSynonyms"]

#MULTILINGUAL_LINGUISTIC_MEASURES
LINGUISTIC_FEATURES = ["idParticipant", "interviewNumber", "text_size", "vocab_size", "hapax_legomena", "hapax_dislegomena",
                "brunet_index", "honore_r_statistics", "ttr", "sichel_s", "yule_k", "entropy", "status"]
