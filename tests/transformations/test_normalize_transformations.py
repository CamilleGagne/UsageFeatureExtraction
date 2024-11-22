import usagefeatureextraction.transformations.normalize as normalize
import usagefeatureextraction.srcreader.textreader as tr
import noisy_speech_eval as nse

#Transform test data into a session object
def helperSessions(text):
    utterances, session_metadata = tr.create_session_object(text, None)
    return nse.Session("test_file", utterances, session_metadata)

def test_remove_leading_zero():
    data = helperSessions(["0il y a un enfant sur un banc."])
    data = normalize.Lexicon._remove_leading_zero(data)
    assert data.utterances[0].tokens[0].text == "il"
    assert data.utterances[0].verbatim_tokens[0].text == "il"

