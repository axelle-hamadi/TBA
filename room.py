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
        self.containers = {} # Conteneurs dans la pièce
        self.characters = {} # PNJ dans la pièce


    # Define the get_exit method.
    def get_exit(self, direction):

        # Return the room in the given direction if it exists.
        if direction in self.exits.keys():
            return self.exits[direction]
        else:
            return None
    
    # Return a string describing the room's exits.
    def get_exit_string(self):
        """Retourne les sorties VISIBLES seulement."""
        exit_string = "Sorties: " 
    
        for direction in self.exits.keys():
            if self.exits.get(direction) is not None:
                # CACHER le O (Ouest) de la Cave (passage secret)
                if self.name == "Cave" and direction == "O":
                    continue  # Ne pas afficher cette direction
            
                exit_string += direction + ", "
    
        exit_string = exit_string.strip(", ")
    
        if exit_string == "Sorties:":
            return "Aucune sortie visible."
    
        return exit_string

    # Return a long description of this room including exits.
    def get_long_description(self):
        """Retourne la description complète de la pièce."""
        if self.dark and not self.light:
            return """
    🌑 L'OBSCURITÉ VOUS ENVELOPPE

    Vous tendez les mains devant vous, mais ne voyez que du noir.
    Des bruits étouffés, des craquements, mais aucune forme discernable.
    Seules les sorties que vous avez mémorisées vous guident...
    Eclairez cette pièce pour en révéler les secrets !

    """ + self.get_exit_string() + "\n"
    
        # Pièce éclairée
        description = f"\nVous {self.description}"

        if hasattr(self, 'containers') and self.containers:
            description += "\nVous remarquez :\n"
            for container_name, container_data in self.containers.items():
                status = ""
                if container_data.get('opened', False):
                    status = " (ouverte)"
                elif container_data.get('locked', False):
                    status = " (verrouillée à clé)"
                else:
                    status = " (fermée - essayez 'open " + container_name + "')"
            
                description += f"- {container_name}{status}\n"
    
        description += self.get_characters_description()
        description += f"\n{self.get_exit_string()}\n"
        return description
    
     
    def get_items_description(self):
        """Retourne une description des objets dans la pièce."""
        if not self.items:
            return ""
    
        result = "\nVous remarquez :\n"
        for item_name, item_data in self.items.items():
            result += f"- {item_name}: {item_data['description']}"
            if 'weight' in item_data:
                result += f" ({item_data['weight']}kg)"
            result += "\n"
        return result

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
    


    def light_up(self, player=None):
        """Allume la pièce et déclenche des événements."""
        if self.dark and not self.light:
            self.light = True
        
            # ÉVÉNEMENT SPÉCIAL : Amelia dans la cave
            if self.name == "Cave" and "amelie" in self.characters:
                print("\n" + "🌟"*30)
            
                print("\nDans un coin sombre, vous distinguez une silhouette...")
                print("C'est AMELIA EARHART, ligotée avec des cordes !")
                print("Elle cligne des yeux, aveuglée par la lumière soudaine.")
                print()
            
                amelia = self.characters["amelie"]
            
                # NOUVEAU DIALOGUE - PAS DE CLÉ NÉCESSAIRE
                dialogue_special = [
                    "Mon Dieu... enfin quelqu'un !",
                    "Je suis Amelia Earhart... ils m'ont ligotée ici.",
                    "Ces rats... porteurs d'une maladie mortelle.",
                    "Une morsure = infection mortelle sans désinfectant.",
                    "Défaites mes liens, je vous en supplie !",
                    "Utilisez la commande 'free' pour me libérer."
                ]
            
                for line in dialogue_special:
                    print(f"Amelia: « {line} »")
            
                print("\n💡 Les cordes semblent juste nouées, pas verrouillées.")
                print("   Vous pourriez les défaire à la main...")
        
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
    

    
    def add_container(self, container_name, description, items=None):
        """Ajoute un conteneur (armoire, coffre, etc.) à la pièce."""
        self.containers[container_name] = {
            'description': description,
            'locked': False,
            'items': items or {},
            'opened': False
        }
    
    def open_container(self, container_name):
        """Ouvre un conteneur et retourne son contenu."""
        if container_name not in self.containers:
            return None
        
        container = self.containers[container_name]
        
        if container['locked']:
            return "locked"
        
        container['opened'] = True
        
        # Transfère les objets du conteneur à la pièce
        for item_name, item_data in container['items'].items():
            self.add_item(item_name, item_data['description'], item_data.get('weight', 1.0))
        
        # Vide le conteneur
        container['items'] = {}
        
        return container
    
    def add_character(self, character):
        """Ajoute un PNJ à la pièce."""
        self.characters[character.name] = character

    def remove_character(self, character_name):
        """Retire un PNJ de la pièce."""
        if character_name in self.characters:
            del self.characters[character_name]
            return True
        return False
    
    def get_characters_description(self):
        """Retourne une description des PNJ dans la pièce."""
        if not self.characters:
            return ""
    
        result = "\nPersonnages présents :\n"
        for char in self.characters.values():
            status = ""
            if hasattr(char, 'sleeping') and char.sleeping:
                status = " 💤 (endormi)"
            elif hasattr(char, 'prisoner') and char.prisoner:
                status = " 🔒 (ligotée)"
            elif "rat" in char.name:
                status = " 🐀"
        
            result += f"- {char.name.capitalize()}: {char.description}{status}\n"
        return result
    