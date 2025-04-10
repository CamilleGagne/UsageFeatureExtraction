.. _measures:

Measures
============
Les mesures sont calculées à partir du texte donné et des annotations fournies dans le format `CHAT <https://talkbank.org/manuals/CHAT.html>`_.
Elles peuvent nécessiter une transformation préalable.
Pour créer une nouvelle mesure et ajouter une dépendence, voir la section 'Ajout de mesure'.

Les mesures sont prises sur un objet Session (provenant de la librairie Noisy-Speech-Evaluation) et retourne un dictionnaire.
Voici une liste des mesures disponibles dans Usage:

Discourse
---------

Expressions
~~~~~~~~~~~
Les mesures suivantes permettent d'observer les expressions utilisées.

.. list-table::

   * - **Mesure**
     - **Description**
   * - nb_expressions
     -  | Indiquent des sons non-linguistiques tels que tousser, rire ou bailler.
        | Les expressions sont entrées par l'usager dans le fichier expressions.json

Pauses
~~~~~~~~
Les mesures suivantes permettent d'observer des caractéristiques qui se rapportent aux pauses faites durant le discours.
Elles utilisent des méthodes provenant de la librairie Noisy-Speech-Evaluation.

.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - filled_pauses
     - Nombre de pause contenant un *filler word* "um", "uh", "er"
   * - pauses_types
     - Nombre de pauses différentes :
           - *short*  : (.) selon le format CHAT
           - *medium* : (..) selon le format CHAT
           - *long*   : (...) selon le format CHAT
           - *total_time_duration_pause* : durée totale des pauses ayant un timestamp.
           - *total_duration_time* : nombre total de pauses ayant un timestamp.
           - *total_pauses* : nombre total de pause calculées

       | L'outil calcul également le nombre de chaque type de POS tags suivant une pause
       | de chaque type.
   * - syllable_pauses
     - Nombre de pauses entre les syllabes (ex: ex: rhi^noceros)
   * - unfilled_pauses
     - Nombre de pauses qui ne contiennent aucun son.


ReferenceChain
~~~~~~~~~~~~~~~~~
Les mesures suivantes permettent d'observer les coréférents utilisés dans le texte.

.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - nb_missing_referent
     - Nombre de pronoms sans référent dans la phrase.
   * - nb_anaphoras
     - Nombre de pronoms ayant un référent antérieur.
   * - nb_cataphoras
     - Nombre de pronoms ayant un référent ultérieur.
   * - mean_coref_length
     - Longeur moyenne des coreferents en terme de phrase.
   * - coref_ratio
     - Ratio du nombre de coréférents par phrase.
   * - coref_chain_count
     - Mesure de dénombrement de la longeur des chaines.
   * - coref_density
     - | Mesure de densité des chaines de coréférents qui calcule
       | la proportion de mot dans les chaines.
   * - coref_mean_distance
     - Longeur moyenne entre les coréférents et leur référents.


Speech
~~~~~~~
Les mesures suivantes permettent d'observer des caractéristiques qui se rapportent au discours.
Elles utilisent des méthodes provenant de la librairie Noisy-Speech-Evaluation.

.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - duration
     - Durée de la session en secondes.
   * - empty_speech
     - Le nombre de mots vides dans la session.
   * - false_start
     - Le nombre de faux-départs fait par le participant.
   * - jargon
     - Le nombre de mots jargon dans la session
   * - mean_length_utterance
     - | Longueur moyenne des énoncés de la session en morphèmes
       | Exclut les révisions, les remplissages (*filler words*) et les propos inintelligibles.
   * - overlaps
     - le nombre de mots qui se chevauchent dans la session.
   * - words_per_minute
     - Nombre de mots par minute.


Lexical
---------

Disfluencies
~~~~~~~~~~~~~
Les mesures suivantes permettent d'observer les disfluences perceptibles dans le discours.
Elles utilisent des méthodes provenant de la librairie Noisy-Speech-Evaluation.

.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - nb_repetitions
     - Nombre de répétitions.
   * - nb_retracings
     - Nombre de séquences retracées.


Diversity
~~~~~~~~~~~
Cette section permet de calculer la richesse et la diversité lexicale. Elle fait souvent appel à deux concepts:
- Le nombre de mots: Nombre de mots total dans la session.
- La taille du vocabulaire: Nombre de mots unique dans la session.


.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - brunet_index
     - Mesure qui utilise le nombre de mots et la taille du vocabulaire.
   * - entropy
     - | Mesure du caractère aléatoire d'un texte qui utilise la distribution de fréquence
       | des mots.
   * - hapax_legomena
     - Nombre de mots qui apparaissent une seule fois dans la session.
   * - hapax_dislegomena
     - Nombre de mots qui apparaissent deux fois dans la session.
   * - honore_r
     - | Mesure qui utilise le nombre de mots, la taille du vocabulaire et le nombre
       | d'hapax legomena.
   * - sichel_s
     - Mesure qui utilise le nombre d'hapax dislegomena
   * - ttr
     - | Type Token Ratio: mesure qui utilise la taille du vocabulaire et le nombre total
       | de mots dans le texte.
   * - yule_k
     - Mesure qui utilise la fréquence des mots dans le texte.



Errors
~~~~~~~
Les mesures suivantes permettent d'observer les différentes erreurs présentent dans le discours.
Elles utilisent des méthodes provenant de la librairie Noisy-Speech-Evaluation.

.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - agrammatic_utterances
     - Nombre d'énoncés agrammatiques dans la session.
   * - disfluency_errors
     - Nombre d'erreurs de disfluence.
   * - generic_errors
     - Nombre d'erreurs génériques.
   * - neologism
     - Nombre de néologismes.
   * - phonological_errors
     - Nombre d'erreurs phonologiques.
   * - semantic_errors
     - Nombre d'erreurs sémantiques.
   * - morphological_errors
     - Nombre d'erreurs morphologiques.


Fragments
~~~~~~~~~~~
Cette section calcule les différentes instances de mots ou phrases incomplètes dans le discours.

.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - nb_incomplete_words
     - Nombre de fragments phonologiques présents dans la session.
   * - nb_incomplete_sentences
     - Nombre de phrases incomplètes.
   * - nb_interjections
     - | Nombre d'interjections dans la session. Les interjections proviennent
       | Les interjections sont entrées par l'usager dans le fichier interjections.json



Lexicon
~~~~~~~~~
Les mesures suivantes permettent d'observer l'aspect lexical d'un discours.
Elles utilisent des méthodes provenant de la librairie Noisy-Speech-Evaluation.

.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - closed_class_words
     - | Nombre de mots de la classe fermée. Ces derniers incluent:
       | les auxiliaires, les prépositions, les conjonctions, les déterminants et les pronoms.
   * - nouns
     - Le nombre de noms dans la session.
   * - open_class_words
     - | Nombre de mots de la classe ouverte dans la session, c-à-d les noms,
       | les verbes, les adjectifs et les adverbes.
   * - pronouns
     - Nombre de pronoms dans la session.
   * - terminator_count
     - Nombre de marques de ponctuation marquant la fin d'un énoncé (+..., +..?, +!?)



Morpho-syntax
-------------
Cette section permet d'observer les marqueurs de partie du discours (POS tag) extrait en utilisant Stanza.

Distribution
~~~~~~~~~~~~~~
.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - upos_measures
     - Nombre et ratio de chaque marqueur de partie du discours.

Syntactic Complexity
~~~~~~~~~~~~~~~~~~~~~~
.. list-table::
   :header-rows: 1

   * - **Mesure**
     - **Description**
   * - mean_syntactic_density
     - Nombre moyen de mots dans chaque type de phrases.
   * - phrase_ratio
     - Ratio du nombre de type de phrase pour le nombre de mot total.
   * - mean_flux_weight
     - Poids moyen des dépendances syntaxiques
   * - max_flux_weight
     - Poid maximum des dépendances syntaxiques dans le fichier
   * - flux_distribution
     - Distribution des poids de dépendance


.. note::
    La notion de 'flux weight' provient de:

    Kahane, S., Yan, C., & Botalla, M.-A. (2017). What are the limitations on the flux
    of syntactic dependencies? Evidence from UD treebanks. Proceedings of the Fourth
    International Conference on Dependency Linguistics (Depling 2017), 76–85.
    Association for Computational Linguistics. https://aclanthology.org/W17-6510/