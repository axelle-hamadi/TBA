

import random

class Character:
    """
    Classe représentant un personnage non-joueur (PNJ).
    """
    
    def __init__(self, name, description, current_room, dialogues=None, roaming=True):
        """
        Initialise un PNJ.
        
        Args:
            name (str): Nom du PNJ
            description (str): Description du PNJ
            current_room (Room): Pièce actuelle du PNJ
            dialogues (list): Liste des dialogues disponibles
            roaming (bool): True si le PNJ peut se déplacer aléatoirement
        """
        self.name = name.lower()  # Nom en minuscules pour les commandes
        self.description = description
        self.current_room = current_room
        self.dialogues = dialogues if dialogues else []
        self.dialog_index = 0  # Pour parcourir les dialogues cycliquement
        self.roaming = roaming
        
    def __str__(self):
        return f"{self.name}: {self.description}"
    
    def get_msg(self):
        """
        Retourne le prochain message de dialogue (cyclique).
        """
        if not self.dialogues:
            return f"{self.name} ne dit rien."
        
        message = self.dialogues[self.dialog_index]
        self.dialog_index = (self.dialog_index + 1) % len(self.dialogues)
        return message
    
    def move(self):
        """
        Déplace le PNJ aléatoirement dans une pièce adjacente.
        Retourne True si déplacé, False sinon.
        """
        if not self.roaming:
            return False
        
        # 50% de chance de bouger
        if random.choice([True, False]):
            # Récupérer les directions disponibles
            available_exits = []
            for direction, room in self.current_room.exits.items():
                if room is not None:
                    available_exits.append((direction, room))
            
            if available_exits:
                # Choisir une direction aléatoire
                direction, new_room = random.choice(available_exits)
                self.current_room = new_room
                return True
        
        return False
    
    def is_in_room(self, room):
        """Vérifie si le PNJ est dans la pièce spécifiée."""
        return self.current_room == room