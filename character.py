
import random

class Character:
    """
    Classe représentant un personnage non-joueur (PNJ).
    """
    
    def __init__(self, name, description, current_room, dialogues=None, 
                 roaming=True, hostile=False, sleeping=False, prisoner=False):
        """
        Initialise un PNJ.
        """
        self.name = name.lower()
        self.description = description
        self.current_room = current_room
        self.dialogues = dialogues if dialogues else []
        self.dialog_index = 0
        self.roaming = roaming
        self.hostile = hostile
        self.sleeping = sleeping
        self.prisoner = prisoner
        self.rescued = False  # Pour Amelia
        self.has_bitten = False  # Pour les rats
        
    def __str__(self):
        status = ""
        if self.sleeping:
            status = " (endormi)"
        elif self.prisoner:
            status = " (prisonnier)"
        return f"{self.name}: {self.description}{status}"
    
    def get_msg(self):
        """
        Retourne le prochain message de dialogue.
        """
        if not self.dialogues:
            return f"{self.name} ne dit rien."
        
        # Si prisonnier et pas encore sauvé
        if self.prisoner and not self.rescued:
            return random.choice([
                "Aidez-moi...",
                "Ils m'ont enfermée ici...",
                "La clé est sur l'officier...",
                "Faites vite avant qu'ils ne reviennent..."
            ])
        
        message = self.dialogues[self.dialog_index]
        self.dialog_index = (self.dialog_index + 1) % len(self.dialogues)
        return message
    
    def move(self, player=None):
        """
        Déplace le PNJ. Les rats peuvent mordre mortellement.
        Retourne un message si quelque chose se passe.
        """
        import random
    
        # RATS MORTELS
        if "rat" in self.name and player:
            rat_room = self.current_room
      
            try:
                from door import Door
                if isinstance(rat_room, Door):
                    print(f"[DEBUG BUG] Rat {self.name} est dans une Door ! Réparation...")
                    return None
            except:
                pass
        
            player_room = player.current_room

            same_room = (rat_room == player_room)
        
            if same_room and not self.has_bitten and random.random() < 0.4:
                damage = random.randint(15, 25)
                player.take_damage(damage)
                player.bitten_by_rat = True
                player.bite_timer = random.randint(3, 5)
                self.has_bitten = True
            
                return f"""
    ⚠️ {self.name.upper()} VOUS MORD SAUVAGEMENT !

    💀 La douleur est atroce ! La plaie saigne abondamment.
    🩸 Vous sentez déjà la fièvre monter...
    ⏳ Vous avez {player.bite_timer} tours pour trouver du DÉSINFECTANT !
    Sinon... l'infection sera fatale.
                """
    
        # DÉPLACEMENT NORMAL (pour PNJs qui bougent)
        if self.roaming and not self.sleeping and not self.prisoner:
            if random.choice([True, False]):

                current_room = self.current_room
            
                try:
                    from door import Door
                    if isinstance(current_room, Door):
                        current_room = current_room.get_destination()
                except:
                    pass 
            
                if not hasattr(current_room, 'exits'):
                    return None
            
                available_exits = []
                for direction, room in current_room.exits.items():
                    if room is not None:

                        try:
                            if isinstance(room, Door):
                                room = room.get_destination()
                        except:
                            pass
                    
                        available_exits.append((direction, room))
            
                if available_exits:
                    direction, new_room = random.choice(available_exits)
                    self.current_room = new_room
                    return None
    
        return None
    
    def wake_up(self):
        """Réveille le PNJ endormi."""
        if self.sleeping:
            self.sleeping = False
            return True
        return False
    
    def rescue(self):
        """Libère le prisonnier (simplifié - pas besoin de clé)."""
        if self.prisoner:
            self.prisoner = False
            self.rescued = True
            self.roaming = True
            return True
        return False
    
    def is_in_room(self, room):
        return self.current_room == room
    
    