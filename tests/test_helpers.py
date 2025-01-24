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

'''
Not needed for now
def pretty_print_dependencies(doc):
    """
    Prints dependencies in a readable format.
    From Stanza: https://stanfordnlp.github.io/stanza/depparse.html
    """
    try:
        print('\n')
        print(*[
            f'id: {word.id}\tword: {word.text}\t\thead id: {word.head}\t\thead: {sent.words[word.head - 1].text if word.head > 0 else "root"}\t\tdeprel: {word.deprel}'
            for sent in doc.sentences for word in sent.words], sep='\n')
    except Exception as e:
        print(e)
'''

def pretty_print_pos(doc):
    """
    Print pos tags in a readable format.
    From Stanza : https://stanfordnlp.github.io/stanza/tokenize.html
    """
    for i, sentence in enumerate(doc.sentences):
        print(f'====== Sentence {i + 1} tokens =======')
        print("{:C}".format(doc))
