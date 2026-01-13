# Define the Room class.
"""
    Représente une pièce dans un jeu d'aventure textuel.

    Une pièce est définie par un nom, une description, et des sorties possibles vers d'autres pièces.
    Chaque sortie est associée à une direction (ex: "nord", "sud").

    Attributs:
        name (str): Le nom de la pièce.
        description (str): Une description textuelle de la pièce.
        exits (dict): Un dictionnaire associant une direction à une autre pièce (Room).

    Méthodes:
        get_exit(direction): Retourne la pièce dans la direction spécifiée, ou None si elle n'existe pas.
        get_exit_string(): Retourne une chaîne de caractères listant les sorties disponibles.
        get_long_description(): Retourne une description détaillée de la pièce, incluant les sorties.

    Exceptions:
        Aucune exception n'est levée par cette classe.

    Exemples:
        >>> salle = Room("Cave", "dans un sous-sol froid et sombre.")
        >>> salle.get_exit_string()
        'Sorties: '
        >>> salle.exits["nord"] = Room("Couloir", "dans un long couloir peu éclairé.")
        >>> salle.get_exit("nord").name
        'Couloir'
        >>> print(salle.get_long_description())
        Vous êtes dans un sous-sol froid et sombre.
        <BLANKLINE>
        Sorties: nord,
        <BLANKLINE>
    """

from item import Item

class Room:

    # Define the constructor. 
    def __init__(self, name, description, dark=False):
        self.name = name
        self.description = description
        self.exits = {}
        self.items = {}
        self.dark = dark  # True si la pièce est sombre
        self.light = False  # True si éclairée (par une lampe)
        self.broken = False  # True si mécanisme cassé


    # Define the get_exit method.
    def get_exit(self, direction):

        # Return the room in the given direction if it exists.
        if direction in self.exits.keys():
            return self.exits[direction]
        else:
            return None
    
    # Return a string describing the room's exits.
    def get_exit_string(self):
        exit_string = "Sorties: " 
        for exit in self.exits.keys():
            if self.exits.get(exit) is not None:
                exit_string += exit + ", "
        exit_string = exit_string.strip(", ")
        return exit_string

    # Return a long description of this room including exits.
    def get_long_description(self):
        """Retourne la description complète de la pièce."""
        if self.dark and not self.light:
            description = f"\nVous {self.description}"
            description += "\nL'obscurité vous enveloppe, dissimulant les détails."
        else:
            description = f"\nVous {self.description}"
            description += self.get_items_description()
            description += f"\n{self.get_exit_string()}\n"
        return description


    def get_inventory(self):
        """Retourne une chaîne formatée représentant le contenu de la pièce."""
        if not self.items:
            return "Il n'y rien ici"
        
        result = "Objet dans cette pièce:\n"
        for item_name, item_data in self.items.items():
            result += f"- {item_name}: {item_data['description']} ({item_data['weight']}kg)\n"
        return result

    def add_item(self, item_name, item_description, weight=1.0):
        """Ajoute un objet avec son poids."""
        self.items[item_name] = {
            'description': item_description,
            'weight': weight
        }
    
    def remove_item(self, item_name):
        """Retire un objet de la pièce."""
        if item_name in self.items:
            del self.items[item_name]
            return True
        return False
    
    def get_items_description(self):
        """Retourne une description des objets dans la pièce."""
        if not self.items:
            return ""
    
        result = "\nDans cette pièce, vous voyez:\n"
        for item_name, item_data in self.items.items(): 
            result += f"- {item_name}: {item_data['description']} (poids: {item_data['weight']}kg)\n"
        return result
    

    def light_up(self):
        """Allume la pièce."""
        if self.dark:
            self.light = True
            return True
        return False
    
    def is_dark(self):
        return self.dark and not self.light
    
    def darken(self):
        """Éteint la lumière dans la pièce."""
        if self.light:
            self.light = False
            return True
        return False

    def repair(self):
        """Répare la pièce si elle était cassée."""
        if self.broken:
            self.broken = False
            return True
        return False