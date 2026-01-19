# Description: The actions module.

# The actions module contains the functions that are called when a command is executed.
# Each function takes 3 parameters:
# - game: the game object
# - list_of_words: the list of words in the command
# - number_of_parameters: the number of parameters expected by the command
# The functions return True if the command was executed successfully, False otherwise.
# The functions print an error message if the number of parameters is incorrect.
# The error message is different depending on the number of parameters expected by the command.


# The error message is stored in the MSG0 and MSG1 variables and formatted with the command_word variable, the first word in the command.
# The MSG0 variable is used when the command does not take any parameter.
MSG0 = "\nLa commande '{command_word}' ne prend pas de paramètre.\n"
# The MSG1 variable is used when the command takes 1 parameter.
MSG1 = "\nLa commande '{command_word}' prend 1 seul paramètre.\n"

class Actions:

    def go(game, list_of_words, number_of_parameters):
        """
        Move the player in the direction specified by the parameter.
        The parameter must be a cardinal direction (N, E, S, O).

        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        Examples:
        
        >>> from game import Game
        >>> game = Game()
        >>> game.setup()
        >>> go(game, ["go", "N"], 1)
        True
        >>> go(game, ["go", "N", "E"], 1)
        False
        >>> go(game, ["go"], 1)
        False

        """
        
        player = game.player
        l = len(list_of_words)
        # If the number of parameters is incorrect, print an error message and return False.
        if l != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG1.format(command_word=command_word))
            return False

        # Get the direction from the list of words.
        direction = list_of_words[1]
        valid_directions = {'N', 'S', 'E', 'O', 'U', 'D'}

        DIR = {
            'N': 'N', 'NORD': 'N',
            'S': 'S', 'SUD': 'S',
            'E': 'E', 'EST': 'E',
            'O': 'O', 'OUEST': 'O',
            'U': 'U', 'UP': 'U',
            'D': 'D', 'DOWN': 'D'
        }
        direction = direction.upper()
        direction = DIR.get(direction)
    
        if direction not in valid_directions:
            print(f"\nDirection non reconnue. Les directions valides sont: N, S, E, O, U, D.\n")
            return False

        if direction not in valid_directions :
            print(f"\nDirection '{direction}' non reconnue. Les directions valides sont: N, S, E, O, U, D.\n")
            return False
        
        # Move the player in the direction specified by the parameter.
        player.move(direction)
        return True
    


    def quit(game, list_of_words, number_of_parameters):
        """
        Quit the game.

        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        Examples:

        >>> from game import Game
        >>> game = Game()
        >>> game.setup()
        >>> quit(game, ["quit"], 0)
        True
        >>> quit(game, ["quit", "N"], 0)
        False
        >>> quit(game, ["quit", "N", "E"], 0)
        False

        """
        l = len(list_of_words)
        # If the number of parameters is incorrect, print an error message and return False.
        if l != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False
        
        # Set the finished attribute of the game object to True.
        player = game.player
        msg = f"\nMerci {player.name} d'avoir joué. Au revoir.\n"
        print(msg)
        game.finished = True
        return True

    def help(game, list_of_words, number_of_parameters):
        """
        Print the list of available commands.
        
        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        Examples:

        >>> from game import Game
        >>> game = Game()
        >>> game.setup()
        >>> help(game, ["help"], 0)
        True
        >>> help(game, ["help", "N"], 0)
        False
        >>> help(game, ["help", "N", "E"], 0)
        False

        """

        # If the number of parameters is incorrect, print an error message and return False.
        l = len(list_of_words)
        if l != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False
        
        # Print the list of available commands.
        print("\nVoici les commandes disponibles:")
        for command in game.commands.values():
            print("\t- " + str(command))
        print()
        return True
    


    def history(game, list_of_words, number_of_parameters):
        if len(list_of_words) != 1:  # "history" sans paramètre
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False
        print(game.player.get_history())  # Affiche l'historique
        return True

    
    def back(game, list_of_words, number_of_parameters):
        if len(list_of_words) != 1:  # "back" sans paramètre
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False

        return game.player.go_back()  # Appelle la méthode go_back du joueur


   
    def inventory(game, list_of_words, number_of_parameters):
        """
        Affiche le contenu de l'inventaire du joueur.
    
        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        """
        # If the number of parameters is incorrect, print an error message and return False.
        l = len(list_of_words)
        if l != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False
        
        # Afficher l'inventaire
        print(game.player.get_inventory())
        return True
    

    def look(game, list_of_words, number_of_parameters):
        """
        Examine la pièce actuelle et affiche sa description complète.
        
        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        """
        l = len(list_of_words)
        if l != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False
    
        player = game.player
        current_room = player.current_room
        print(current_room.get_long_description())
        if not current_room.dark or current_room.light:
                items_description = current_room.get_items_description()
                if items_description:
                    print(items_description)
        return True
    

    def take(game, list_of_words, number_of_parameters):
        """
        Prend un objet dans la pièce actuelle.
        
        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        """
        l = len(list_of_words)
        # If the number of parameters is incorrect, print an error message and return False.
        if l != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG1.format(command_word=command_word))
            return False
        
        item_name = list_of_words[1]
        player = game.player
        current_room = player.current_room
        
        # Vérifier si l'objet est dans la pièce
        if item_name in current_room.items:
            item_data = current_room.items[item_name]
            item_description = item_data['description']
            item_weight = float(item_data['weight'])
        
        # Essaie d'ajouter l'objet
            if player.add_item(item_name, item_description, item_weight):
                current_room.remove_item(item_name)
                print(f"Vous avez pris l'objet '{item_name}' ({item_weight}kg)")
                # AFFICHE LE POIDS ACTUEL
                print(f"Poids actuel: {player.current_weight:.2f}kg/{player.max_weight}kg")
            # Le message d'erreur (trop lourd) est déjà dans add_item()
        else:
            print(f"Il n'y a pas de '{item_name}' dans cette pièce.")
            if current_room.items:
                print("Objets disponibles dans cette pièce:")
                for available_item in current_room.items.keys():
                    print(f"  - {available_item}")
    
        return True
    
    def drop(game, list_of_words, number_of_parameters):
        """
        Dépose un objet de l'inventaire dans la pièce actuelle.
        
        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        """
        l = len(list_of_words)
        # If the number of parameters is incorrect, print an error message and return False.
        if l != number_of_parameters + 1:
            command_word = list_of_words[0]
            print(MSG1.format(command_word=command_word))
            return False
        
        item_name = list_of_words[1]
        player = game.player
        
        if player.has_item(item_name):
            # Récupère le poids avant de supprimer
            item_data = player.inventory[item_name]
            item_weight = player.inventory[item_name]['weight']
            item_description = player.inventory[item_name]['description']
        
            # Dépose l'objet
            player.current_room.add_item(item_name, item_description, item_weight)
            player.remove_item(item_name)
            print(f"Vous avez déposé: {item_name} ({item_weight}kg)")
            # AFFICHE LE POIDS ACTUEL
            print(f"Poids actuel: {player.current_weight:.2f}kg/{player.max_weight}kg")
        else:
            print(f"Vous n'avez pas de '{item_name}' dans votre inventaire.")
        return True


    def use_item(game, list_of_words, number_of_parameters):
        """
        Utilise un objet spécial directement.
    
        Args:
            game (Game): The game object.
            list_of_words (list): The list of words in the command.
            number_of_parameters (int): The number of parameters expected by the command.

        Returns:
            bool: True if the command was executed successfully, False otherwise.

        """
        l = len(list_of_words)
        if l != 2:  # Exactement "use" + nom_objet
            command_word = list_of_words[0]
            print(MSG1.format(command_word=command_word))
            print("Exemple: 'use lampe'")
            return False
    
        item_name = list_of_words[1].lower()
        player = game.player
    
        # Vérifier si le joueur possède l'objet
        if not player.has_item(item_name):
         
            print(f"Vous ne possédez pas de '{item_name}'.")
            return False
    
        # Utiliser l'objet directement
        return player.use_item(item_name)
    

    def status(game, list_of_words, number_of_parameters):
        """Affiche l'état du joueur."""
        if len(list_of_words) != 1:
            print(MSG0.format(command_word=list_of_words[0]))
            return False
    
        return game.player.check_status()
    


    def health(game, list_of_words, number_of_parameters):
        """Affiche l'état de santé du joueur."""
        if len(list_of_words) != 1:
            command_word = list_of_words[0]
            print(MSG0.format(command_word=command_word))
            return False
    
        player = game.player
        health_bar = "█" * (player.health // 10) + "░" * (10 - player.health // 10)
    
        print(f"\n❤️  ÉTAT DE SANTÉ DE {player.name.upper()} :")
        print(f"   [{health_bar}] {player.health}/{player.max_health}")
    
        if player.health == player.max_health:
            print("   💪 En pleine forme !")
        elif player.health >= 70:
            print("   👍 Bon état")
        elif player.health >= 40:
            print("   😟 Légèrement blessé")
        elif player.health >= 20:
            print("   🤕 Gravement blessé - cherchez du désinfectant !")
        else:
            print("   🚨 CRITIQUE - Soins urgents nécessaires !")
    
        if player.wounded:
            print("   ⚠️  Vous saignez - utilisez du désinfectant")
    
        return True


    def open_container(game, list_of_words, number_of_parameters):
        """Ouvre un conteneur (armoire, coffre, etc.)."""
        l = len(list_of_words)
        if l < 2:
            print("Ouvrir quoi ? Exemple: 'open armoire'")
            return False
    
        container_name = " ".join(list_of_words[1:])
        player = game.player
        current_room = player.current_room
    
        if container_name not in current_room.containers:
            print(f"Il n'y a pas de '{container_name}' ici.")
            return False
    
        container = current_room.containers[container_name]
    
        if container['opened']:
            print(f"L'{container_name} est déjà ouverte.")
            return True
    
        if container['locked']:
            print(f"🔒 L'{container_name} est verrouillée.")
            print(f"   Peut-être avez-vous besoin d'une clé...")
            return False
    
        # Ouvre le conteneur
        result = current_room.open_container(container_name)
    
        if result == "locked":
            print(f"🔒 L'{container_name} est verrouillée.")
        elif result:
            print(f"🔓 Vous ouvrez l'{container_name}...")
            print(f"   À l'intérieur, vous trouvez :")
        
            # Affiche le contenu original
            for item_name in container.get('items', {}).keys():
                print(f"   - {item_name}")
        
            print(f"\n💡 Les objets sont maintenant disponibles dans la pièce.")
            print(f"   Utilisez 'look' pour les voir, puis 'take <objet>'.")
            return True
    
        return False
