import usagefeatureextraction.srcreader.textreader as tr
import noisy_speech_eval as nse

#Transforms strings in session object for testing
def make_session_object(text, language):
    utterances, session_metadata = tr.create_session_object(text, None)
    return nse.Session("test_file", utterances, session_metadata, language)
