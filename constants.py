import os
#PATHS
DIRECTORY = os.path.dirname(os.path.abspath(__file__))
CLEANED_DIALOG_PATH = DIRECTORY + '/out/CleanedDialogs/Original/'
CLEANED_DIALOG_SYN_PATH = DIRECTORY + '/out/CleanedDialogs/SynonymReduced/'
MARKERS_DISTRIBUTION_PATH = DIRECTORY + '/out/ExtractedFeatures/discursive_markers_distribution.csv'
TAGGED_DIALOG_OUTPUT_PATH = DIRECTORY + '/out/TaggedDialogs/'
ADJUSTED_DIALOG_OUTPUT_PATH = DIRECTORY + '/out/TaggedDialogsAdjusted/'

#MULTILINGUAL_TEXT_NORMALIZER
CLEANING_MEASURES = ["nbPausesTotal", "nbPausesShort", "nbPausesMedium", "nbPausesLong",
                     "nbPausesOther", "nbExpressions", "nbInterjections", "nbIncWords",
                     "nbIncPhrases", "nbErrors", "nbRepetitions", "nbRetracings", "nbSynonyms"]


#APP.PY
# Liste des marqueurs discursifs avec l'explication
discursifs = ["nbRetracingsRatio",
              "nbPausesLongRatio",
              "nbPausesOtherRatio",
              "nbRepetitionsRatio",
              "nbExpressionsRatio",
              "nbPausesMediumRatio",
              "nbIncPhrasesRatio",
              "nbErrorsRatio",
              "nbPausesShortRatio",
              "nbIncWordsRatio",
              "nbInterjectionsRatio"]

explanations = {
    "nbRetracingsRatio": "Le nombre de reprises par rapport au nombre total de mots prononcés.",
    "nbPausesLongRatio": "Le nombre de pauses longues par rapport au nombre total de mots prononcés.",
    "nbPausesOtherRatio": "Le nombre d'autres pauses par rapport au nombre total de mots prononcés.",
    "nbRepetitionsRatio": "Le nombre de répétitions de mots par rapport au nombre total de mots prononcés.",
    "nbExpressionsRatio": "Le nombre d'expressions par rapport au nombre total de mots prononcés.",
    "nbPausesMediumRatio": "Le nombre de pauses de longueur moyenne par rapport au nombre total de mots prononcés.",
    "nbIncPhrasesRatio": "Le nombre de phrases incomplètes par rapport au nombre total de phrases prononcées.",
    "nbErrorsRatio": "Le nombre d'erreurs de langage par rapport au nombre total de mots prononcés.",
    "nbPausesShortRatio": "Le nombre de pauses courtes par rapport au nombre total de mots prononcés.",
    "nbIncWordsRatio": "Le nombre de mots incomplets par rapport au nombre total de mots prononcés.",
    "nbInterjectionsRatio": "Le nombre d'interjections par rapport au nombre total de mots prononcés."
}

# Liste des marqueurs de discours avec l'explication
pos = ["adjRatio",
       "adpRatio",
       "advRatio",
       "auxRatio",
       "conjRatio",
       "cconjRatio",
       "detRatio",
       "intjRatio",
       "nounRatio",
       "numRatio",
       "partRatio",
       "pronRatio",
       "punctRatio",
       "sconjRatio",
       "verbRatio"]

pos_labels = {
    "adjRatio": "Le nombre d'adjectifs par rapport au nombre total de mots prononcés.",
    "adpRatio": "Le nombre d'adpositions par rapport au nombre total de mots prononcés.",
    "advRatio": "Le nombre d'adverbes par rapport au nombre total de mots prononcés.",
    "auxRatio": "Le nombre d'auxiliaires par rapport au nombre total de mots prononcés.",
    "conjRatio": "Le nombre de conjonctions par rapport au nombre total de mots prononcés.",
    "cconjRatio": "Le nombre de conjonctions de coordination par rapport au nombre total de mots prononcés.",
    "detRatio": "Le nombre de déterminants par rapport au nombre total de mots prononcés.",
    "intjRatio": "Le nombre d'interjections par rapport au nombre total de mots prononcés.",
    "nounRatio": "Le nombre de noms par rapport au nombre total de mots prononcés.",
    "numRatio": "Le nombre de nombres par rapport au nombre total de mots prononcés.",
    "partRatio": "Le nombre de particules par rapport au nombre total de mots prononcés.",
    "pronRatio": "Le nombre de pronoms par rapport au nombre total de mots prononcés.",
    "punctRatio": "Le nombre de signes de ponctuation par rapport au nombre total de mots prononcés.",
    "sconjRatio": "Le nombre de conjonctions de subordination par rapport au nombre total de mots prononcés.",
    "verbRatio": "Le nombre de verbes par rapport au nombre total de mots prononcés."
}

# Liste des marqueurs d'expressivité avec l'explcation
ling=["text_size",
      "vocab_size",
      "hapax_legomena",
      "hapax_dislegomena",
      "brunet_index",
      "honore_r_statistics",
      "ttr",
      "sichel_s",
      "yule_k",
      "entropy"]

ling_explanation = {
    'text_size': 'La taille du texte en nombre de caractères.',
    'vocab_size': 'Le nombre de mots uniques dans le texte.',
    'hapax_legomena': 'Le nombre de lemmes qui n\'apparaissent qu\'une seule fois dans le texte.',
    'hapax_dislegomena': 'Le nombre de lemmes qui n\'apparaissent que deux fois dans le texte.',
    'brunet_index': 'L\'indice de Brunet, une mesure de la richesse lexicale.',
    'honore_r_statistics': 'La statistique R de Honoré, une mesure de la richesse lexicale.',
    'ttr': 'Le taux de raresse de type (Type-Token Ratio).',
    'sichel_s': 'L\'indice de Sichel, une mesure de la richesse lexicale.',
    'yule_k': 'L\'indice K de Yule, une mesure de la diversité lexicale.',
    'entropy': 'L\'entropie du texte, une mesure de la diversité lexicale.'
}

# Liste des mesures phonétiques
phon=[
    "mean_1","mean_2","mean_3","mean_4","mean_5","mean_6","mean_7","mean_8","mean_9","mean_10","mean_11","mean_12","mean_13","kurtosis_1","kurtosis_2","kurtosis_3","kurtosis_4","kurtosis_5","kurtosis_6","kurtosis_7","kurtosis_8","kurtosis_9","kurtosis_10","kurtosis_11","kurtosis_12","kurtosis_13","skewness_1","skewness_2","skewness_3","skewness_4","skewness_5","skewness_6",
    "skewness_7","skewness_8","skewness_9","skewness_10","skewness_11","skewness_12","skewness_13","variance_1","variance_2","variance_3","variance_4","variance_5","variance_6","variance_7","variance_8","variance_9","variance_10","variance_11","variance_12","variance_13"
]
