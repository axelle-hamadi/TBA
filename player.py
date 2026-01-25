# Define the Player class.
"""
    Représente un joueur dans un jeu d'aventure textuel.

    Le joueur peut se déplacer entre les pièces et interagir avec l'environnement.

    Attributs:
        name (str): Le nom du joueur.
        current_room (Room): La pièce actuelle où se trouve le joueur.

    Méthodes:
        move(direction): Déplace le joueur dans la direction spécifiée, si possible.

    Exceptions:
        Aucune exception n'est levée par cette classe.

    Exemples:
        >>> salle1 = Room("Salle 1", "dans une salle vide.")
        >>> salle2 = Room("Salle 2", "dans une salle avec une porte au nord.")
        >>> salle1.exits["nord"] = salle2
        >>> joueur = Player("Axelle")
        >>> joueur.current_room = salle1
        >>> joueur.move("nord")
        Vous êtes dans une salle avec une porte au nord.
        <BLANKLINE>
        Sorties: nord,
        <BLANKLINE>
        True
        >>> joueur.move("est")
        Aucune porte dans cette direction !
        <BLANKLINE>
        False
    """
from item import Item

class Player():

    # Define the constructor.
    def __init__(self, name, max_weight=5.0):
        self.name = name
        self.current_room = None
        self.history = []
        self.inventory = {}
        self.max_weight = max_weight  # Poids maximum en kg
        self.current_weight = 0.0  # Poids actuel en kg
        self.hiden = False  # True si le joueur est caché
        self.health = 100  # Points de vie (0-100)
        self.max_health = 100
        self.wounded = False  # True si blessé
        self.bitten_by_rat = False
        self.bite_timer = 5  # Tours avant mort
        self.infected = False  # Infection active
        self.infection_damage = 10  # Dégâts par tour d'infection

    
    # Define the move method.
    def move(self, direction):
        # Get the next location from the exits dictionary of the current room.
        next_location = self.current_room.exits.get(direction) 

        # If the next location is None, print an error message and return False.
        if next_location is None:
            print("\nAucune porte dans cette direction !\n")
            return False
    
        # Vérifier si c'est une porte
        try:
            from door import Door
            is_door = isinstance(next_location, Door)
        except:
            is_door = False
    
        if is_door:
            print(f"\n🚪 {next_location}")
        
            if next_location.locked:
                print(f"🔒 Cette porte est verrouillée !")
            
                # Vérifier si le joueur a la clé
                if next_location.required_key:
                    if self.has_item(next_location.required_key):
                        print(f"💡 Vous avez {next_location.required_key} dans votre inventaire.")
                        print(f"   Utilisez: use {next_location.required_key}")
                    else:
                        print(f"🔑 Il vous faut: {next_location.required_key}")
            
                return False
        
            # Si déverrouillée, obtenir la vraie pièce
            next_room = next_location.get_destination()
        else:
            # C'est une pièce normale directement
            next_room = next_location
    
        # Add the current room to the history before moving.
        if not self.history or self.history[-1] != self.current_room:
            self.history.append(self.current_room)

        self.current_room = next_room
        print(f"\n📍 Vous entrez dans: {self.current_room.name}")
        print(self.current_room.get_long_description())
        return True
    
    def get_history(self):
        if not self.history:
            return "Aucune pièce visitée précédemment."
        return "Pièces visitées précédemment:\n" + "\n".join([f"- {room.name}" for room in self.history])

    def go_back(self):
        if len(self.history) < 1:
            print("\nImpossible de revenir en arrière : aucun historique.\n")
            return False
        previous_room = self.history.pop()  # Récupère la dernière pièce visitée
        self.current_room = previous_room
        print(self.current_room.get_long_description())
        return True

    def get_inventory(self):
        if not self.inventory:
            return "Votre inventaire est vide."
    
        result = f"Vous avez dans votre inventaire ({self.current_weight:.1f}kg/{self.max_weight}kg):\n"
        for item_name, item_data in self.inventory.items():
            result += f"- {item_name}: {item_data['description']} ({item_data['weight']}kg)\n"
        return result
    
    def add_item(self, item_name, item_description, weight=1.0):
        """Ajoute un objet seulement si le poids le permet."""
        # Calcule le nouveau poids total
        new_weight = self.current_weight + weight
        
        # Vérifie si le joueur peut porter l'objet
        if new_weight > self.max_weight:
            print(f"\nImpossible de prendre '{item_name}': trop lourd !")
            print(f"Poids actuel: {self.current_weight:.1f}kg / {self.max_weight}kg")
            print(f"L'objet pèse: {weight}kg")
            return False
        
        # Ajoute l'objet
        self.inventory[item_name] = {
            'description': item_description,
            'weight': weight
        }
        self.current_weight = new_weight
        return True

    def remove_item(self, item_name):
        """Retire un objet et met à jour le poids."""
        if item_name in self.inventory:
            weight = self.inventory[item_name]['weight']
            del self.inventory[item_name]
            self.current_weight -= weight
            return True
        return False
    
    def has_item(self, item_name):
        """Vérifie si le joueur possède un objet dans son inventaire."""
        return item_name in self.inventory
    

    def get_current_weight(self):
        """Retourne le poids actuel que le joueur porte."""
        return self.current_weight
    
    def can_carry(self, additional_weight):
        """Vérifie si le joueur peut porter un poids supplémentaire."""
        return self.get_current_weight() + additional_weight <= self.max_weight
    




    
    def use_item(self, item_name):
        """Utilise un objet spécial directement."""
        if not self.has_item(item_name):
            print(f"Vous ne possédez pas de {item_name}.")
            return False
    
        # Lampe - allume/éteint avec système de cache
        if item_name == "lampe":
            return self.use_torch_with_hide()
        
        # Page de journal - affiche le message
        elif item_name == "page_journal":
            journal_text = """
        
            "Ils m’ont enfermée. La clé est près de l’aigle.
            """
            print("📜 Vous parvenez a déchiffrer un texte manuscrit:")
            print(journal_text)
            return True
    
        # Dossier - donne des informations
        elif item_name == "dossier":
            dossier_text = """
            📁 CONFIDENTIEL - OPÉRATION ZÉPHYR

    À l’intérieur, une note manuscrite, attire votre attention : « Transport demain à l’aube. »
    Glissée entre une photo d'avion et un plan de vol annoté, vous apercevez une lettre qui semble avoir été consultée en hâte.
    « Amelia Earhart sait ce que nous ignorons : comment traverser le Pacifique sans se crasher. Son avion, l'Electra, est équipé de technologies que nous n’avons pas. 
    Ses réponses nous sont cruciales. Capturons-la. Interrogeons-la. Et si elle résiste, le froid sibérien saura la faire parler. La gloire de l’URSS n’a pas de prix. »
    Signé : Yakovlev
    À détruire après lecture.
            """
            print("📁 La poussière s’envole quand vous soulevez délicatement la couverture en cuir craquelé :")
            print(dossier_text)
            return True
        
        # carte - donne des indices
        elif item_name == "carte":
            print("""
        🗺️  VOUS DÉPLIEZ LA CARTE DE L'ÎLE :

    ╔═══════════════════════════════════════════════════════════════╗      
    ║ ╭──────────╮     O     ╭──────────╮                           ║
    ║ │  PLAGE   │ ───────→  │  PHARE   │                            ║
    ║ ╰─────┬────╯(cle_phare)╰──────────╯                          ║
    ║       E                                                       ║
    ║       ↓                                                       ║
    ║ ╭──────────╮     D     ╭──────────╮                           ║
    ║ │ ENTRÉE   │ ───────→  │  CAVE    │                            ║
    ║ ╰─────┬────╯ (cle_myst)╰─────┬────╯                           ║
    ║       E                      O ⭐SECRET⭐                      ║                      
    ║       ↓                      ↓                                ║ 
    ║ ╭──────────╮     E     ╭──────────╮     E     ╭──────────╮    ║  
    ║ │ BUREAU   │ ───────→  │ COULOIR  │           │ PASSAGE  │     ║ 
    ║ ╰─────┬────╯           ╰─────┬────╯           ╰─────┬────╯    ║    
    ║       S                      │                      E         ║ 
    ║       ↓                      E                      ↓         ║
    ║ ╭──────────╮           ╭──────────╮           ╭──────────╮    ║
    ║ │ ATELIER  │           │ CHAMBRE  │           │  PHARE   │    ║
    ║ ╰──────────╯           ╰──────────╯           ╰──────────╯    ║
    ║                              ↑                                ║
    ║                              S                               ║
    ║                              ↑                                ║
    ║                         ╭──────────╮                         ║
    ║                         │ S.RADIO  │                         ║
    ║                         ╰─────┬────╯                         ║
    ║                               N                              ║
    ║                               ↑                              ║
    ║                         ╭──────────╮                         ║
    ║                         │ S.CARTES │                         ║ 
    ║                         ╰──────────╯                         ║    
    ║                                                              ║
    ╚═══════════════════════════════════════════════════════════════╝  

""")
    
    # Révéler le passage secret
            if not hasattr(self, 'secrets_known'):
                self.secrets_known = []
    
            if "passage_cave" not in self.secrets_known:
                self.secrets_known.append("passage_cave")
                print("\n" + "═" * 50)
                print("💡 PASSAGE SECRET DÉCOUVERT !")
                print("   Dans la CAVE : tapez 'go O' afin d'y accéder")
                print("═" * 50)
    
            return True
        
        # Clé mystérieuse - déverrouille automatiquement les portes verrouillées dans la pièce
        elif item_name == "cle_mysterieuse":
            print("🔑 La clé mystérieuse brille faiblement...")
            # Chercher une porte verrouillée dans la pièce actuelle
            for direction, exit_loc in self.current_room.exits.items():
                if exit_loc is not None:
                    try:
                        from door import Door
                        if isinstance(exit_loc, Door) and exit_loc.locked:
                            if exit_loc.required_key == "cle_mysterieuse":
                                if exit_loc.unlock("cle_mysterieuse"):
                                    print("\n" + "─" * 40)
                                    print("💡 PORTE DÉVERROUILLÉE !")
                                    print(f"   Maintenant tapez 'go {direction}' pour entrer.")
                                    print("─" * 40)
                                    return True
                    except:
                        continue

            print("Aucune porte ne semble correspondre à cette clé ici.")
            return True
    
        # Clé phare - déverrouille le phare
        elif item_name == "cle_phare":
            print("🔑 La clé du phare est lourde et ancienne...")
            door_unlocked = False
    
            for direction, exit_loc in self.current_room.exits.items():
                if exit_loc is not None:
                    try:
                        from door import Door
                        if isinstance(exit_loc, Door) and exit_loc.locked:
                            if exit_loc.required_key == "cle_phare":
                                if exit_loc.unlock("cle_phare"):
                                    door_unlocked = True
                                    print("\n" + "═" * 50)
                                    print("🔓 PORTE DU PHARE OUVERTE !")
                            
                                    if self.current_room.name == "Plage":
                                        print("   Depuis la Plage, tapez 'go O' pour entrer au Phare")
                                    else:
                                        print(f"   Tapez 'go {direction}' pour utiliser cette porte")
                            print("═" * 50)
                    except:
                        continue
    
            if not door_unlocked:
                print("Aucune porte du phare à déverrouiller ici.")
    
            return True
    
        # Pièce mécanique - pour réparer
        elif item_name == "piece_mecanique":
            print("🔩 Vous examinez la pièce mécanique complexe...")
            # Vérifier si on est au phare et s'il est cassé
            if self.current_room.name == "Phare" and hasattr(self.current_room, 'broken') and self.current_room.broken:
                print("🔧 La pièce s'insère parfaitement dans le mécanisme !")
                print("✨ Le phare est maintenant opérationnel !")
                # Logique pour réparer
                return True
    
            print("(Elle semble provenir d'un mécanisme de phare)")
            return True
    
        # Miroir - pour réfléchir la lumière
        elif item_name == "miroir":
            print("🪞 Le miroir reflète votre image...")
            # Vérifier si on est au phare et s'il est réparé
            if self.current_room.name == "Phare" and hasattr(self.current_room, 'broken') and not self.current_room.broken:
                print("🌟 Vous orientez le miroir vers le mécanisme...et là un puissant rayon de lumière jaillit !")
                print("✨ Votre signal alertera sans doute vos alliés !")
                # Événement spécial
                return True
    
            print("(Il pourrait réfléchir la lumière du phare)")
            return True
        
        # Désinfectant - pour soigner et désinfecter une morsure de rat
        elif item_name == "desinfectant":
            print("🧴 VOUS UTILISEZ LE DÉSINFECTANT...")
    
            # SAUVE des infections mortelles
            if hasattr(self, 'bitten_by_rat') and self.bitten_by_rat:
                print("   💉 VOUS NETTOYEZ LA MORSURE !")
                print("   L'infection est stoppée net !")
        
                self.bitten_by_rat = False
                if hasattr(self, 'infected'):
                    self.infected = False
                if hasattr(self, 'bite_timer'):
                    self.bite_timer = 5
        
                # Soigne un peu
                old_health = self.health
                self.health = min(self.max_health, self.health + 20)
                healed = self.health - old_health
                print(f"   Santé: {old_health} → {self.health}/{self.max_health} (+{healed})")
        
                print("   👍 L'infection est neutralisée !")
            else:
                # Soigne normalement
                if self.health < self.max_health:
                    old_health = self.health
                    self.health = min(self.max_health, self.health + 40)
                    healed = self.health - old_health
                    print(f"   Santé: {old_health} → {self.health}/{self.max_health} (+{healed})")
                else:
                    print("   Vous êtes déjà en pleine forme.")
    
            # Consomme l'objet
            self.remove_item("desinfectant")
            print("   (Le désinfectant est maintenant vide)")
    
            return True
 

    def use_torch_with_hide(self):
        """Allume ou éteint la lampe avec système de cachette."""
        if not hasattr(self.current_room, 'dark'):
            print("*Vous tripotez la lampe, indécis...*")
            return False
    
        # Initialiser hidden si besoin
        if not hasattr(self, 'hidden'):
            self.hidden = False
    
        if self.current_room.dark:
            if not self.current_room.light:
                print("💡 **LA LUMIÈRE VOUS DÉNONCE**")
                print("   Le faisceau perce les ténèbres, vous révélant des objets dissimulés.")
                print("   Néanmoins toute présence hostile vous repérera immédiatement.")

                if self.current_room.name == "Cave" and hasattr(self.current_room, 'characters'):
                    if "amelie" in self.current_room.characters:
                        print("\n" + "="*60)
                    self.current_room.light_up(self)
                    print("="*60)

                self.current_room.light = True
                self.hidden = False

                print(self.current_room.get_long_description())

                return True
            
            else:
                # S'éteindre pour se cacher
                self.current_room.light = False
                self.hidden = True
                print("   Vous vous dissimulez dans l’obscurité.")
                print("   Silencieux, invisible, prêt à surprendre...")
                print(self.current_room.get_long_description())
                return True
        else:
            # Pièce déjà lumineuse
            self.hidden = False
            print("💡 La lumière est déjà allumée : vous êtes visible par tous, soyez prudent !.")
            return True
        
    def check_status(self):
        """Affiche l'état du joueur."""
        status = f"\n=== ÉTAT DE {self.name.upper()} ==="
        status += f"\n🎒 Poids: {self.current_weight:.1f}kg/{self.max_weight}kg"
        status += f"\n📍 Position: {self.current_room.name}"

        if hasattr(self, 'hidden'):
            if self.hidden:
                status += "\n👤 État: **CACHÉ** dans l'ombre"
            else:
                status += "\n👤 État: **VISIBLE**"

        if self.current_room.dark:
            if self.current_room.light:
                status += "\n💡 Lumière: Lampe allumée"
            else:
                status += "\n🌑 Lumière: Dans le noir"

        status += f"\n📦 Inventaire: {len(self.inventory)} objet(s)"
        print(status)
        return True
    

    
    def take_damage(self, amount):
        """Le joueur prend des dégâts."""
        self.health = max(0, self.health - amount)
        if self.health <= 30:
            self.wounded = True
            print(f"⚠️  Vous êtes blessé ! Santé: {self.health}/{self.max_health}")
        return self.health > 0
    
    def heal(self, amount):
        """Soigne le joueur."""
        old_health = self.health
        self.health = min(self.max_health, self.health + amount)
        healed = self.health - old_health
        
        if self.health > 30:
            self.wounded = False
        
        print(f"❤️  Santé: {old_health} → {self.health}/{self.max_health} (+{healed})")
        
        if self.health == self.max_health:
            print("💪 Vous êtes en pleine forme !")
        
        return healed
    
    def update_infection(self):
        """Met à jour l'état d'infection et peut tuer le joueur."""
        if self.bitten_by_rat and self.bite_timer > 0:
            self.bite_timer -= 1
        
            # Messages d'avertissement
            if self.bite_timer == 3:
                print("\n🔥 La morsure s'enflamme ! Infection dans 3 tours...")
                print("   Cherchez du DÉSINFECTANT URGENCE !")
        
            elif self.bite_timer == 1:
                print("\n💀 L'INFECTION SE PROPAGE ! Dernier tour avant mort...")
                print("   DÉSINFECTANT ou vous êtes FINI !")
                self.take_damage(5)
        
            # MORT si timer à 0
            elif self.bite_timer == 0:
                print("\n" + "="*50)
                print("☠️  INFECTION FATALE !")
                print("   La fièvre vous consume...")
                print("   Les hallucinations commencent...")
                print("="*50)
            
                self.infected = True
                self.bite_timer = 999
    
        # Dégâts continus si infecté
        if self.infected:
            self.take_damage(self.infection_damage)
        
            # Message aléatoire d'agonie
            agony_messages = [
                "La fièvre vous brûle de l'intérieur...",
                "Vous délirez... les murs bougent...",
                "La morsure suppure du pus noir...",
                "Votre vision se trouble..."
            ]
            import random
            if random.random() < 0.3:
                print(f"   💀 {random.choice(agony_messages)}")
        
            # MORT si santé à 0
            if self.health <= 0:
                print("\n" + "💀"*20)
                print("VOUS ÊTES MORT !")
                print("Cause : Infection de morsure de rat")
                print("Solution manquée : Désinfectant")
                print("💀"*20)
                return True  # Le joueur est mort
    
        return False  # Le joueur est vivant