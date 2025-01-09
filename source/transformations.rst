Transformations
==================


Nlp
------
Cette classe de transformation prend en entrée un objet Session et retourne un Document Stanza.

Postagging
~~~~~~~~~~~
Un modèle Stanza est appliqué à l'objet session en fonction de la langue passée dans le paramètre de configuration.
Si aucun langage n'est explicitement passé, le code utilisera l'anglais par défaut.

Le paramètre 'correction' permet d'indiquer si certaines corrections pré-déterminées doivent être apportées
aux résultats obtenus des modèles. Par défaut, le code applique les corrections.


Normalize
---------
Cette classe permet de normaliser le texte.

Lexicon
~~~~~~~~~~~
Applique des transformations pré-déterminées afin de nettoyer le texte. Valide seulement pour les textes en français.