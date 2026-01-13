

class Door:
    """
    Représente une porte qui peut être verrouillée.
    """
    def __init__(self, destination_room, locked=False, required_key=None, description="Une porte"):
        self.destination_room = destination_room
        self.locked = locked
        self.required_key = required_key  # Nom de la clé nécessaire
        self.description = description

    def __str__(self):
        if self.locked:
            return "🚪 Porte verrouillée"
        return "🚪 Porte ouverte"
    
    def unlock(self, key_name):
        """Tente de déverrouiller la porte avec une clé."""
        if self.locked and self.required_key == key_name:
            self.locked = False
            return True
        return False
    
    def is_locked(self):
        return self.locked
    
    def get_destination(self):
        return self.destination_room