.. _readers:

Readers
==========
Usage Feature Extraction accepte deux types de fichier:

CHA
------
Le lecteur de fichiers CHA permet de lire un fichier ayant une extension .cha ou .chat.
Le lecteur utilise la librairie Noisy-Speech-Evaluation pour retourner un objet de type Session
contenant plusieurs informations extraites du format CHAT.


TEXT
-------
Le lecteur de fichier texte permet de lire un fichier ayant une extension .txt et le transforme
en une instance de fichier Session. Puisque le texte n'est pas au format .CHAT, aucune information
ne peut être extraite, mais cela permet au fichier d'être utilisé dans les pipelines.