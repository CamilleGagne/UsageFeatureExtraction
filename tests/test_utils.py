import usagefeatureextraction.srcreader.textreader as tr
import noisy_speech_eval as nse


#To remove, helps make a session object to create testing data
def make_session_object(text):
    utterances, session_metadata = tr.create_session_object(text, None)
    return nse.Session("test_file", utterances, session_metadata)