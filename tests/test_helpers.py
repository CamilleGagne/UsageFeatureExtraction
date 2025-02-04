import usagefeatureextraction.srcreader.textreader as tr
import noisy_speech_eval as nse


def make_session_object(text, language):
    """
    Fonction that transforms a text input into a session object. Used to create test data.

    :param text: Text to transform
    :param language: Language used in the text
    :returns: Returns a session object
    """
    utterances, session_metadata = tr.create_session_object(text, None)
    return nse.Session("test_file", utterances, session_metadata, language)
