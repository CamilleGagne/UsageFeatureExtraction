.. Usage documentation master file, created by
  sphinx-quickstart on Thu Jan  9 12:06:05 2025.
  You can adapt this file completely to your liking, but it should at least
  contain the root `toctree` directive.


Quickstart
==============


Usage Feature Extraction est une librairie qui permet d'extraire des caractéristiques linguistiques
de fichiers utilisant le format de transcription `CHAT <https://talkbank.org/manuals/CHAT.html>`_.


La librairie fonctionne à l'aide de pipelines pouvant effectuer des transformations ou calculer des mesures.


.. toctree::
  :maxdepth: 1
  :caption: Contents:


  measures
  transformations
  readers
  contributions


Créer un pipeline
===================
Usage Feature Extraction utilise un orchestrateur permettant d'exécuter plusieurs tâches en tenant compte des dépendances que certaines tâches peuvent avoir. Par exemple, la mesure *pos_distribution*
nécessite que la transformation *postagging* ait eu lieu avant de pouvoir être calculée. Les tâches disponibles
sont indiquées dans le fichier **dependencies.json**, utilisé par l'orchestrateur. Certaines tâches, telle que *postagging*, peuvent
avoir des paramètres permettant à l'utilisateur d'indiquer un comportement. La valeur de ces paramètres peut être ajoutée dans le fichier de
configuration.


.. note::

  Pour le moment, le fichier dependencies.json se trouve dans tests/dynexec.
  Il devrait contenir toutes les tâches créer et constitue un gold standard.


Il existe deux méthodes pour créer un pipeline. Dans les extraits de code suivant, **path** fait référence au chemin
contenant le fichier *dependencies.json* et **file_path** fait référence au chemin contenant le fichier de format
.chat ou .text. La langue devrait être ajustée pour représenter celle du fichier.


Run_all
~~~~~~~~
Run_all permet d'exécuter toutes les mesures présentes dans le fichier de dépendances. L'exemple ci-bas indique la valeur du
paramètre "postagging_corrections".

.. code-block:: python

  orch = Orchestrator(path, {"lang": "en", "postagging_corrections" : False})
  data = orch.run_all([file_path])


Run_measures
~~~~~~~~~~~~~
Run_measures permet de spécifier à l'orchestrateur quelles mesures devraient être appliquée
au fichier.


.. code-block:: python

     orch = Orchestrator(path, {"lang": "fr"})
     data = orch.run_measure([file_path], ["measure1", "measure2",])


