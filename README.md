# 🌍 *Le dernier vol d'Amélia Earhart*

**Un jeu d’aventure textuel immersif inspiré de la disparition de l'aviatrice Amélia Earhart**

---

## 🎮 **Guide Utilisateur**

### 📥 **Installation**
1. **Prérequis** :
   - Python 3.11 ou supérieur.
   - Un terminal (ou IDE comme VSCode/PyCharm).


### 🚀 **Premiers pas**

1. Lance le jeu avec `python main.py`.
2. Entre ton nom quand le jeu te le demande.
3. Utilise `look` pour examiner la pièce où tu te trouves.
4. Explore avec `go <direction>` (ex: `go E` pour aller à l’est).
5. Ramasse des objets avec `take <objet>` (ex: `take lampe`).


---
## 📜 **Description**

Juillet 1940, île d’Howland, Pacifique Sud. Vous êtes un reporter envoyé en secret pour élucider  la mystérieuse disparition d’Amelia Earhart, célèbre aviatrice du XXème siècle dont personne n’a retrouvé la trace depuis trois ans. Officiellement, c’est un accident. Mais en débarquant sur l’île, vous découvrez des affaires dissimulées ainsi qu'un hangar abandonné qui semble désormais être un repère soviétique. En explorant davantage, vous trouvez Amelia enfermée dans une cave, droguée et interrogée. Les Soviétiques reviennent bientôt. Vos choix détermineront l'issue de l'histoire: parviendrez-vous à la sauver ou serez-vous également détenu avec elle ? Explorez les lieux, résolvez les énigmes et percez le mystère avant qu’il ne soit trop tard.

## Scénario Gagnant

Pour gagner, le joueur doit :
1.	Explorer les pièces pour collecter des objets clés (lampe, cle_phare, cle_mysterieuse, piece_mecanique, miroir).
2.	Réparer le phare (en utilisant la piece_mecanique trouvée dans l’Atelier).
3.	Allumer le phare pour signaler sa position et être secouru.
4.	Utiliser les objets de soin (desinfectant, bandages) pour maintenir sa santé (notamment lors de l'attaque de rats)
5. Rester discret (dans certaines pièces, l'obscurité est de mise pour éviter d'être repéré, il vaut donc parfois mieux éteindre sa lampe torche !)

## Scénario Perdant

Si le joueur ne parvient pas à récolter les éléments nécéssaires à la poursuite du jeu, alors il peut:
1. Mourir (santé à 0)
2. Rester bloqué sans solution (ex : porte verrouillée sans clé)
3. Etre capturé (visible dans un endroit contenant des soldats)


## Commande: Description, Exemple

go <direction>: Se déplacer (N/E/S/O/U/D), go E
take <objet>: Ramasser un objet, take cle_phare
drop <objet>: Déposer un objet, drop lampe
use <objet>: Utiliser un objet,,use cle_phare 
open <conteneur>: Ouvrir un conteneur, open armoire
look: Examiner la pièce actuelle, look
inventory: Voir son inventaire, inventory
health: Vérifier sa santé, health
quit: Quitter le jeu, quit
help: permet de voir l'ensemble des commandes présentes dans le jeu, help

## 🎯 Quête Principale

1. Explorer l’île (plage, hangar, phare, cave, atelier…).
2. Trouver des objets clés :
cle_phare (pour accéder au phare).
piece_mecanique (pour réparer le phare).
carte et dossier (pour comprendre l’histoire de l’île).
3. Comprendre ce qu'il s'est passé :
Lire les dossiers top secret
Trouver les commanditaires de l'enlèvement d'Amélia Earhart
Découvrir les raisons de cet enlèvement
4. Trouver une issue sécurisée pour fuir avec Amélia

## 🎮 **Guide Développeur**

### Diagramme de classe (Mermaid)

classDiagram
    class Game {
        -finished: bool
        -rooms: list[Room]
        -commands: dict[Command]
        -player: Player
        -history: list[str]
        +setup()
        +play()
        +process_command()
    }

    class Room {
        -name: str
        -description: str
        -items: dict[Item]
        -exits: dict[Room]
        -dark: bool
        +add_item()
        +add_container()
    }

    class Player {
        -name: str
        -current_room: Room
        -inventory: dict[Item]
        -health: int
        +take_item()
        +drop_item()
    }

    class Command {
        -name: str
        -description: str
        -action: function
        -num_params: int
    }

    class Item {
        -name: str
        -description: str
        -weight: float
    }

    class Door {
        -target_room: Room
        -locked: bool
        -required_key: str
    }

    Game "1" *-- "1" Player
    Game "1" *-- "*" Room
    Game "1" *-- "*" Command
    Room "1" *-- "*" Item
    Room "1" *-- "*" Door


## 🛠 Perspectives d’Amélioration


1. Gameplay :

Ajouter un système de dialogue avec des PNJ (ex : le soldat qui dort dans la chambre).
Implémenter un timer pour augmenter la tension.

2. Technique :

Sauvegarde/Chargement de partie (pour ne pas perdre toute son avancée si on quitte le jeu)
Interface graphique simple 

3. Optimisation :

Refactoriser le code pour utiliser des design patterns (ex : Observer pour les événements).
Ajouter des tests unitaires.

