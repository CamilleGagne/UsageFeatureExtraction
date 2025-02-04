Transformations
==================


Nlp
------
Cette classe de transformation prend en entrée un objet Session et retourne un Document Stanza.

Postagging
~~~~~~~~~~~
Un modèle Stanza est appliqué à l'objet session en fonction de la langue passée dans le paramètre de configuration.
Si aucun langage n'est explicitement passé, le code utilisera l'anglais par défaut.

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