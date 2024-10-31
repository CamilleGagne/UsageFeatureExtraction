from usagefeatureextraction.dynexec.MeasureInterface import MeasureInterface
from usagefeatureextraction.nlp_util import Tag
from usagefeatureextraction.nlp_util import UniversalPOS

'''
Fonctions disponibles dans NSE, basee sur le %mor tier et le tagging de NSE:
data.count_bound_morphemes
data.count_free_morphemes
'''

#TODO: Posttagging doit etre refait au grand complet. Les fonctions suivantes sont celles utilisees dans usAge(ancien) et sont gardee a titre indicatif.
class Postagging(MeasureInterface):
    def calculate(self, data, config: {}) -> {}:
        '''
        load models (english, french)
        extract tags
        adjust them depending on language
        if french, count adjustments
        '''
        return None

    #TODO: calculer la frequence et le ratio pour: ADJ, CONJ, NOUN, ADP, VERB, AUX_VERB.
    @staticmethod
    def _calculate_pos_frequency(pos_tags):
        """
        This function calculates the distribution of the UNIVERSAL POS tags (frequency).
        For better results, make sure the tags have been universalized before.

        Parameters
        ----------
        pos_tags: array of tags to calculate distribution

        Returns
        ----------
        pos_distribution: array of float values corresponding the POS tag distribution (frequency and ratio)
        total_word_count: word count the current POS tags list
        """
        from collections import defaultdict

        pos_distribution = defaultdict(int)
        total_word_count = 0

        for pos_tag in pos_tags:
            if type(pos_tag) is Tag:
                if pos_tag.tag:
                    if pos_tag.tag != UniversalPOS.PUNCT_TAG:
                        total_word_count += 1
                    if pos_tag.tag in UniversalPOS.UNIVERSAL_TAGSET:
                        pos_distribution[pos_tag.tag] += 1

        return pos_distribution, total_word_count

#Ajustement des pos tag
    @staticmethod
    def adjust_pos_tags_fr(pos_tags):
        """
        This function adjust POS tags made by spaCy.
        Parameters: pos_tags: list of POS tags
        Returns
        -------
        pos_tags: list of adjusted POS tags
        adjustment_count: the number of adjustments made on the list of POS tags
        """
        adjustment_count = 0

        for previous_tag, current_tag in zip(pos_tags, pos_tags[1:]):
            if type(current_tag) is Tag and type(previous_tag) is Tag:
                # For a pattern like "des --> de les"
                if current_tag.original.lower() == "les" and previous_tag.original.lower() == "de":
                    current_tag.original = "des"
                    current_tag.lemma = "de les"
                    current_tag.tag = "ADP"
                    adjustment_count += 1
                    pos_tags.remove(previous_tag)

                # For a pattern like "du --> de le"
                elif current_tag.original.lower() == "le" and previous_tag.original.lower() == "de":
                    current_tag.original = "du"
                    current_tag.lemma = "de le"
                    current_tag.tag = "ADP"
                    adjustment_count += 1
                    pos_tags.remove(previous_tag)

                # For a pattern like "sommes --> sommer" précédé par "nous"
                elif current_tag.original.lower() == "sommes" and current_tag.lemma.lower() == "sommer" and previous_tag.original.lower() == "nous":
                    current_tag.lemma = "être"
                    current_tag.tag = "ADP"
                    adjustment_count += 1

                # TODO: reintegrer ou enleveer
                # We extract determinants for the information coverage task (will be used for information coverage task)
                # if current_tag.tag == UniversalPOS.DET_TAG:
                #     pos_tags.remove(current_tag)
                #     adjustment_count += 1

        return pos_tags, adjustment_count

    @staticmethod
    def _adjust_pos_tags_en(pos_tags):
        """
        This function adjust POS tags made by spaCy.
        Parameters: pos_tags: list of POS tags
        Returns
        -------
        adjusted_pos_tags: list of adjusted POS tags
        results: list of different types of adjustment made on the current list of POS tags
        """

        adjusted_pos_tags = []

        class Results:
            compose_count: int = 0
            conj_count: int = 0
            tag_reduction_count: int = 0
            looks_like_count: int = 0
            aux_count: int = 0

        results = Results()

        dialog = []
        curr_sentence = []
        for tag in pos_tags:
            if type(tag) is Tag:
                curr_sentence.append(tag)
            else:
                dialog.append(curr_sentence)
                curr_sentence = []

        for sentence in dialog:
            adjusted_sentence, results.compose_count = Postagging.compose_tagging(sentence, results.compose_count)
            # adjusted_sentence, results.conj_count = resolve_conjunctions(adjusted_sentence, results.conj_count)
            # adjusted_sentence, results.tag_reduction_count = recude_tags(adjusted_sentence, results.tag_reduction_count)
            adjusted_sentence, results.looks_like_count = Postagging.extract_looks_like(adjusted_sentence,
                                                                             results.looks_like_count)
            adjusted_sentence, results.aux_count = Postagging.identify_auxiliary_verbs(adjusted_sentence, results.aux_count)

            adjusted_pos_tags.extend(adjusted_sentence)
            adjusted_pos_tags.append("\n")

        return adjusted_pos_tags, results


#Fonctions utilitaires pour l'ajustements
    @staticmethod
    def compose_tagging(current_sentence, adjustment_count):
        """
        This function compose POS tags made by spaCy.

        Parameters
        ----------
        current_sentence: list of words in the current sentence to be processed
        adjustment_count: previous count of the number of adjustments made in the current sentence for the compose_tagging function

        Returns
        -------
        adjusted_sentence: list of adjusted POS tags
        adjusted_count: number of adjustments made in the current sentence for the compose_tagging function
        """

        be_pos_flag = False

        adjusted_sentence = []

        for current_tag in current_sentence:
            adjusted_tag = current_tag
            # We don't incorporate the word "throat", because in DementiaBank
            # it is a mark of participants clearing their throats
            if (current_tag.lemma == "throat"):
                del current_tag
                continue

            if (
                    current_tag.tag == UniversalPOS.VERB_TAG and current_tag.original == "\'re" and current_tag.lemma == "\'re"):
                # For those cases in which the verb "be"
                # in the form "'re" is not lemmatized as "be"
                adjusted_tag = Tag(current_tag.original, "be", current_tag.tag)
                adjustment_count += 1

            if (be_pos_flag):
                # Some verbs ending in "ing" (VBG) were incorrectly marked as nouns
                # Example: "while/IN woman/NN 's/POS walking/NN with/IN ..."
                # Should be: "while/IN woman/NN 's/POS walking/VBG with/IN ..."
                if (current_tag.original.endswith("ing") and current_tag.tag != UniversalPOS.VERB_TAG):
                    adjusted_tag = Tag(current_tag.original, current_tag.lemma, UniversalPOS.VERB_TAG)
                    adjustment_count += 1

                if (current_tag.lemma != "throat"):
                    be_pos_flag = False

            if (
                    current_tag.tag == UniversalPOS.ADP_TAG and current_tag.original == "\'s" and current_tag.lemma == "\'s"):
                # For those cases in which the verb "be" in the form "'s" was tagged
                # as "POS" -possesive adposition- (vast majority of 's/POS mentions in DementiaBank)
                adjusted_tag = Tag(current_tag.original, "be", UniversalPOS.VERB_TAG)
                be_pos_flag = True
                adjustment_count += 1

            adjusted_sentence.append(adjusted_tag)

        return adjusted_sentence, adjustment_count

    @staticmethod
    def extract_looks_like(current_sentence, adjustment_count):
        """
        This function removes "looks like" form found in transcriptions as it is not wanted in the context of the
        Cookie Theft Picture description task.

        Parameters
        ----------
        current_sentence: list of words in the current sentence to be processed
        adjustment_count: previous count of the number of adjustments made in the current sentence for the compose_tagging function

        Returns
        -------
        adjusted_sentence: list of adjusted POS tags
        adjusted_count: number of adjustments made in the current sentence for the compose_tagging function
        """

        adjusted_sentence = []
        look_flag = False
        it_flag = False
        as_flag = False

        for pos_tag in current_sentence:
            if (pos_tag.lemma == "it"):
                # Adding the 'it' tuple:
                adjusted_sentence.append(pos_tag)
                # turning on the "it" flag
                it_flag = True
            else:
                if (pos_tag.lemma == "look"):
                    # Adding the 'look' tuple:
                    adjusted_sentence.append(pos_tag)
                    # turning on the "Look" flag
                    look_flag = True
                else:
                    if (pos_tag.lemma == "like"):
                        if (look_flag):
                            # deleting the verb 'look'
                            del adjusted_sentence[-1]
                            adjustment_count += 1
                            if (it_flag):
                                # deleting the preposition "it" (marked as a noun)
                                del adjusted_sentence[-1]
                                adjustment_count += 1
                        else:
                            # Adding the tuple "like":
                            adjusted_sentence.append(pos_tag)

                        look_flag = False
                        it_flag = False
                        as_flag = False
                    else:
                        if (pos_tag.lemma == "as"):
                            if (look_flag):
                                as_flag = True
                            # Adding the 'as' tuple:
                            adjusted_sentence.append(pos_tag)
                        else:
                            if (pos_tag.lemma == "though" or pos_tag.lemma == "if"):
                                if (as_flag):
                                    # deleting 'as'
                                    del adjusted_sentence[-1]
                                    adjustment_count += 1
                                    # deleting 'look'
                                    del adjusted_sentence[-1]
                                    adjustment_count += 1
                                    if (it_flag):
                                        # deleting the preposition "it" (marked as a noun)
                                        del adjusted_sentence[-1]
                                        adjustment_count += 1
                                look_flag = False
                                it_flag = False
                                as_flag = False
                            else:
                                adjusted_sentence.append(pos_tag)
                                look_flag = False
                                it_flag = False
                                as_flag = False

        return adjusted_sentence, adjustment_count

    @staticmethod
    def identify_auxiliary_verbs(current_sentence, adjustment_count):
        """
        This function identifies auxiliary verbs as they are not explicitly tagged with spaCy
        This rule-based function is made accordingly with https://en.wikipedia.org/wiki/Auxiliary_verb#List_of_auxiliaries_in_English
        We cover most of the auxiliary verbs, but this is part of an incremental work and can be adapted.

        Parameters
        ----------
        current_sentence: list of words in the current sentence to be processed
        adjustment_count: previous count of the number of adjustments made in the current sentence for the compose_tagging function

        Returns
        -------
        adjusted_sentence: list of adjusted POS tags
        adjusted_count: number of adjustments made in the current sentence for the compose_tagging function
        """

        adjusted_sentence = []

        for idx, current_tag in enumerate(current_sentence):
            adjusted_tag = current_tag
            # "Be" (progressive) E.g.: He is sleeping.
            # "Be" (passive) E.g.: They were seen.
            # "Can" (deontic) E.g.: I can swim.
            # "Can" (epistemic) E.g.: Such things can help.
            # "Could" (deontic) E.g.: I could swim..
            # "Could" (epistemic) E.g.: That could help.
            # "Have" (perfect aspect) E.g.: They have understood.
            # "May" (epistemic modality) E.g.: That may take place.
            # "Might" (epistemic modality) E.g.: We might give it a try.
            # "Must" (epistemic modality) E.g.: It must have rained.
            # "Should" (deontic modality) E.g.: You should listen.
            # "Should" (epistemic modality) E.g.: That should help.
            # "Will" (epistemic modality) E.g.: We will eat pie.
            # "Will" (future tense) E.g.: The sun will rise tomorrow at 6:03.
            # "Will" (habitual aspect) E.g.: He will make that mistake every time.
            # "Would" (epistemic modality) E.g.: Nothing would accomplish that.
            # "Would" (future-in-the-past tense) E.g.: After 1990, we would do that again.
            if (
                    current_tag.lemma == "be" or current_tag.lemma == "can" or current_tag.lemma == "have" or current_tag.lemma == "may" or current_tag.lemma == "must"
                    or current_tag.lemma == "should" or current_tag.lemma == "will") and (
                    current_tag.tag == UniversalPOS.VERB_TAG
                    and (idx < len(current_sentence) - 1) and current_sentence[idx + 1].tag == UniversalPOS.VERB_TAG):
                adjusted_tag = Tag(current_tag.original, current_tag.lemma, UniversalPOS.AUX_TAG)
                adjustment_count += 1

            # "Do" (do-support/emphasis) E.g.: You did not understand.
            # "Do" (question) E.g.: Do you like it?
            # "May" (deontic modality) E.g.: May I stay?
            # "Must" (deontic modality) E.g.: You must not mock me.
            # "Need" (deontic modality) E.g.: You need not water the grass.
            # "Ought" (deontic modality) E.g.: You ought to play well.
            # "Shall" (deontic modality) E.g.: You shall not pass.
            # "Would" (habitual aspect) E.g.: Back then we would always go there.
            elif (
                    current_tag.lemma == "do" or current_tag.lemma == "may" or current_tag.lemma == "must" or current_tag.lemma == "need" or current_tag.lemma == "shall"
                    or current_tag.lemma == "would") and (current_tag.tag == UniversalPOS.VERB_TAG
                                                          and (idx < len(current_sentence) - 2) and current_sentence[
                                                              idx + 2].tag == UniversalPOS.VERB_TAG):
                adjusted_tag = Tag(current_tag.original, current_tag.lemma, UniversalPOS.AUX_TAG)
                adjustment_count += 1

            adjusted_sentence.append(adjusted_tag)

        return adjusted_sentence, adjustment_count