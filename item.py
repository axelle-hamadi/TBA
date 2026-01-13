
class Item:
    """
    Représente un objet dans le jeu d'aventure.
    
    Attributs:
        name (str): Le nom de l'objet.
        description (str): La description de l'objet.
        weight (float): Le poids de l'objet en kg.
        
    Méthodes:
        __str__(): Retourne une représentation textuelle de l'objet.
    """

    def __init__(self, name, description, weight):
        self.name = name
        self.description = description
        self.weight = weight

    def __str__(self):
        return f"{self.name} : {self.description} ({self.weight} kg)"

