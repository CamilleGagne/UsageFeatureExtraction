import usagefeatureextraction.transformations.normalize as normalize
import tests.test_helpers as utils


class TestNormalize:
    def test_remove_leading_zero(self):
        data = utils.make_session_object(["0il y a un enfant sur un banc."], {'fr'})
        data = normalize.Lexicon._remove_leading_zero(data)
        assert data.utterances[0].tokens[0].text == "il"
        assert data.utterances[0].verbatim_tokens[0].text == "il"
