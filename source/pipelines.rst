Extraire des données
=====================
Usage Feature Extraction (UFE) utilise un orchestrateur permettant d'exécuter plusieurs tâches dans le but d'obtenir des mesures linguistiques.
Les mesures disponibles sont décrites dans la section :ref:`measures` et les formats de fichier acceptés sont décrits dans la section :ref:`readers`.

Orchestrateur
~~~~~~~~~~~~~~~

.. class:: Orchestrator(config, path)

   Pour utiliser UFE, il faut d'abord instancier un Orchestrateur permettant de gérer les différentes tâches à calculer.

   :param dict config: Configuration permettant de déterminer la langue à utiliser et les paramètres de certaines mesures.
   :param str path: Argument optionel permettant de définir un fichier de pipelines custom.


.. code-block:: python

    orch = Orchestrator({"lang": "en", "postagging_corrections" : False})

.. note::
    Les parametres disponibles sont indiqués dans la section :ref:`transformations`


.. function:: run_all(files)

   Run_all permet d'exécuter tous les pipelines présents dans le fichier interne de dépendances de l'application. Cette fonction
    retourne un dictionnaire contenant toutes les mesures pouvant êtres extraites.

   :param list[str] | str files: Liste de fichiers ou path contenant les fichiers à traiter.
   :returns: Dictionnaires de mesures.
   :rtype: dict

.. code-block:: python

  orch = Orchestrator({"lang": "en"})
  single_file = orch.run_all([mypath/filename])
  multiple_files = orch.run_all(directorypath)


.. function:: run_measures(files, measures)

   Run_measures permet de spécifier à l'orchestrateur quelles mesures devraient être appliquées sur les fichiers. Une liste complète
   des mesures disponibles se trouve dans la section Measures.

   :param list[str] | str files: Liste de fichiers ou path contenant les fichiers à traiter.
   :param list[str] measures: Liste des mesures à calculer.
   :returns: Dictionnaires de mesures.
   :rtype: dict


.. code-block:: python

     orch = Orchestrator({"lang": "fr"})
     data = orch.run_measure(file_path, ["measure1", "measure2",])




Pipeline
~~~~~~~~~~~~
Il est possible de créer des pipelines personnalisées pouvant être réutiliser. Les pipelines doivent être décrites dans un fichier
json. Le path du fichier doit ensuite être indiqué lors de l'instantiation de l'orchestrateur.

.. code-block:: json

     {
        "pipelines": [
            ["cha", "lexicon","pauses", "errors"],
            ["cha", "fragments", "disfluencies", "normalize", "speech"]
        ]
    }

.. code-block:: python

     orch = Orchestrator({"lang": "fr"}, pipeline_path)
     data = orch.run_all(file_path)





