import os

import log_config
import src.multilingual_text_normalizer as normalizer
'''
import src.multilingual_pos_tagger as tagger
import src.english_pos_adjustment as eng_pos
import src.french_pos_adjustment as fr_pos
import src.multilingual_pos_distribution as dist
import src.multilingual_linguistic_measures as ling_measures
import src.multilingual_phonetic_measures as phon_measures
'''
logger = log_config.setup_logger()
DIRECTORY = os.path.dirname(os.path.abspath(__file__))
#Était necessaire dans le UI, mais hardcodé pour le moment
input_value="DementiaBank"

# Execute une partie du pipeline activate (permet de retourner les fichiers csv dans /out/ExtractedFeatures: pos_distribution.csv, linguistic_features.csv et discursive_markers_distribution.csv avec des transcripts anglais
def run_pipeline(value,file_path):
    try:
        if value:
            logger.info('Running')
            normalizer.start_normalizer({'corpus': file_path,
                                         'interjections': os.path.join(DIRECTORY, "language_configurations", value, "interjections.cfg"),
                                         'expressions': os.path.join(DIRECTORY,"language_configurations", value, "expressions.cfg"),
                                         'synonymes': os.path.join(DIRECTORY, "language_configurations", value, "synonyms.json"),
                                          'output': DIRECTORY + 'out/ExtractedFeatures/'+'/discursive_markers_distribution.csv'
                                        })
            '''
            tagger.start_pos_tagging('out/CleanedDialogs/PAR/SynonymReduced', value, is_verbose)
            if value=='en':
                eng_pos.start_pos_adjustment('out/TaggedDialogs/', is_verbose)
            if value =='fr':
                fr_pos.start_pos_adjustment('out/TaggedDialogs/', is_verbose)

            dist.start_pos_distribution('out/TaggedDialogsAdjusted/','out/ExtractedFeatures/'+input_value+'/pos_distribution.csv',is_verbose)
            ling_measures.start_ling_measures('out/TaggedDialogsAdjusted/','out/ExtractedFeatures/'+input_value+'/linguistic_features.csv',is_verbose)
            '''
    except Exception as e:
        logger.debug(str(e))
        # Renvoyer une message d'erreur à l'utilisateur en cas d'erreur
        return f"Une erreur s'est produite dans def run_pipeline: {str(e)}"

# Execute l'autre partie du pipeline activate (permet de retourner le fichier csv dans /out/ExtractedFeatures: phonetic_features.csv avec des audios
def run_pipeline_pho(file_path):
    try:
        phon_measures.start_phon_measures(file_path, os.path.join("out", "ExtractedFeatures", input_value, "phonetic_features.csv"))
    except Exception as e:
        return f"Une erreur s'est produite dans def run_pipeline: {str(e)}"


# Exécute run_pipeline pour le corpus anglais DementiaBank
if __name__ == '__main__':
    input_value = 'en'
    directory_path = os.path.join(DIRECTORY, 'DementiaBank')
    run_pipeline(input_value,directory_path)



