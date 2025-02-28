.. _pipelines:

Pipeline
~~~~~~~~~~~~
Les pipelines disponibles dans UsAge sont les suivantes:

.. list-table::

   * - **Nom**
     - **Description**
     - **Mesures**
   * - FullPipeline
     -  Exécute toutes les mesures.
     - | lexicon, pauses, errors, expressions,fragments,
       | disfluencies, normalize, speech, lexical_diversity


Pipeline personnalisées
------------------------

Il est possible de créer des pipelines personnalisées pouvant être réutiliser. Les pipelines doivent être décrites dans un fichier
json. Le path du fichier doit ensuite être indiqué lors de l'instantiation de l'orchestrateur.

.. code-block:: json

     {
      "pipelines":
        [
            {
                "name": "First Pipeline",
                "description": "This is my first custom pipeline",
                "measures":  ["cha", "lexicon","pauses", "errors"]
            },
            {
                "name": "Second Pipeline",
                "description": "This is my second custom pipeline",
                "measures": ["cha", "fragments", "disfluencies", "normalize", "speech"]
            }
        ]
     }

.. code-block:: python

     orch = Orchestrator({"lang": "fr"}, pipeline_path)
     data = orch.run_pipeline(file_path, ['Second Pipeline'])
