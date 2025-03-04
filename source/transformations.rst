.. _transformations:

Transformations
==================
Certaines mesures nécessitent que des transformations aient été préalablement apportées au fichier. Ces transformations sont
indiquées dans le fichier **dynexec/dependencies.json** décrivant les mesures disponibles et sont gérées automatiquement par
Usage Feature Extraction lorsqu'une mesure est demandée.

Nlp
------

Coréférence
~~~~~~~~~~~~~
Les coréférents sont extraits à l'aide de l'outil `Stanza <https://stanfordnlp.github.io/stanza/coref.html>`_.


Postagging
~~~~~~~~~~~
Un `modèle Stanza <https://stanfordnlp.github.io/stanza/pos.html>`_ est appliqué à l'objet Session en fonction de la langue passée dans le paramètre de configuration.
Si aucune langue n'est explicitement passée, le code utilisera l'anglais par défaut. Les POS tags obtenus sont ensuite
ajoutés à l'objet session, dans la propriété token.pos. Si cette propriété avait déjà une valeur, celle-ci est écrasée
par l'étiquette provenant du modèle Stanza. La valeur d'origine des pos est conservée dans la propriété tokens.original_pos.

.. list-table::
   :header-rows: 1

   * - **Paramètres**
     - **Description**
     - **Défaut**
   * - postagging_corrections
     -  | Indique si certaines corrections pré-déterminées doivent être apportées
        | aux résultats obtenus par le modèle.
     - True



Normalize
---------
Cette classe permet de normaliser le texte.

Lexicon
~~~~~~~~~~~
Applique des transformations pré-déterminées afin de nettoyer le texte. Valide seulement pour les textes en français.