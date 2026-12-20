
Vérifie en particulier ces points :

- la tâche est `ready`, exactement à la révision de l’événement : un événement ancien ne doit pas relancer une révision plus récente ;
- la session n’est pas déjà en train de tourner ;
- un même événement, répété ou reçu plusieurs fois en même temps, ne relance qu’une seule fois la même révision ;
- un refus ne bloque pas une relance légitime plus tard ;
- si les fichiers sont illisibles ou si la tâche est inconnue, réponds `REFUSE`.
