Contributions
==================

Ajouter une mesure ou une transformation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
* Ajouter la fonction désirée dans le fichier correspondant à sa contribution.
* Si la fonction transforme le texte, ajoutez-là dans le répertoire Transformations. Si la fonction retourne un dictionnaire de mesure, ajoutez-là dans le répertoire Mesures.
* Ajouter la nouvelle fonctionnalité dans le fichier tests/dynexec/dependencies.json en réutilisant le format présent.
* Ajouter un test unitaire pour la nouvelle fonctionnalité dans le fichier homonyme se trouvant dans le dossier **tests**.
* Ajouter une définition de la votre contribution dans la documentation.
    * Si la mesure provient d'un article, ajouter la référence dans la documentation.

Ajouter une dépendance
~~~~~~~~~~~~~~~~~~~~~~~~~
Pour ajouter une dépendance à une mesure ou une transformation:

* Trouvez l'item à modifier dans le fichier **tests/dynexec/dependencies.json**
* Ajouter l'élément de dépendance dans la liste "dependencies" de l'item.

Assurez-vous d'indiquer les mesures ou transformations de dépendance dans le bon ordre.

Ajouter de la documentation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~
La documentation est créée à l'aide de Sphinx et ReadTheDocs et utilise le langage reStructuredText.
Pour faire un ajout:

* Ouvrer le dossier **source** et sélectionner la page que vous souhaitez modifier.

Une fois votre contribution ajoutée, entrer les commandes suivantes dans votre terminal:

.. code-block:: console

   make clean
   make html