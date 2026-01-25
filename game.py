# Description: Game class

# Import modules

from room import Room
from player import Player
from command import Command
from actions import Actions
from door import Door
from character import Character
from quest import Quest, QuestManager

DEBUG = True

class Game:

    # Constructor
    def __init__(self):
        self.finished = False
        self.rooms = []
        self.commands = {}
        self.player = None
        self.history = []
        self.alert_level = 0  # 0: calme, 1: méfiant, 2: alerte, 3: chasse
        self.turn_count = 0
    
    # Setup the game
    def setup(self):

        # Setup commands

        help = Command("help", " : afficher cette aide", Actions.help, 0)
        self.commands["help"] = help
        quit = Command("quit", " : quitter le jeu", Actions.quit, 0)
        self.commands["quit"] = quit
        go = Command("go", " <direction> : se déplacer dans une direction cardinale (N, E, S, O, U, P)", Actions.go, 1)
        self.commands["go"] = go
        history = Command("history", " : afficher l'historique des déplacements", Actions.history, 0)
        self.commands["history"] = history
        back = Command("back", " : revenir à la pièce précédente", Actions.back, 0)
        self.commands["back"] = back
        inventory = Command("inventory", " : afficher l'inventaire du joueur", Actions.inventory, 0)
        self.commands["inventory"] = inventory
        look = Command("look", " : examiner la pièce actuelle", Actions.look, 0)
        self.commands["look"] = look
        take = Command("take", " <item> : prendre un objet", Actions.take, 1)
        self.commands["take"] = take
        drop = Command("drop", " <item> : déposer un objet", Actions.drop, 1)
        self.commands["drop"] = drop
        check = Command("check", " : vérifier le contenu de l'inventaire", Actions.inventory, 0)
        self.commands["check"] = check
        use = Command("use", " <item> [target] : utiliser un objet, éventuellement sur une cible", Actions.use_item, 1)
        self.commands["use"] = use
        status_cmd = Command("status", " : afficher le statut du joueur", Actions.status, 0)
        self.commands["status"] = status_cmd
        health_cmd = Command("sante", " : afficher l'état de santé", Actions.health, 0)
        self.commands["sante"] = health_cmd
        open_cmd = Command("open", " <conteneur> : ouvrir un conteneur (armoire, coffre)", Actions.open_container, 1)
        self.commands["open"] = open_cmd
        talk = Command("talk", " <character> : parler à un personnage", Actions.talk, 1)
        self.commands["talk"] = talk
        free_cmd = Command("free", " : libérer un prisonnier ", Actions.free, 0)
        self.commands["free"] = free_cmd
        quests_cmd = Command("quests", " : afficher la liste des quêtes", Actions.quests, 0)
        self.commands["quests"] = quests_cmd
        quest_cmd = Command("quest", " <titre> : afficher les détails d'une quête", Actions.quest, 1)
        self.commands["quest"] = quest_cmd
        activate_cmd = Command("activate", " <titre> : activer une quête", Actions.activate, 1)
        self.commands["activate"] = activate_cmd
        rewards_cmd = Command("rewards", " : afficher vos récompenses", Actions.rewards, 0)
        self.commands["rewards"] = rewards_cmd


        # Setup rooms

        plage = Room("Plage", "arrivez sur la plage. L’atmosphère est calme, presque trop silencieuse. Un sac militaire repose là, à moitié enterré, laissant percevoir une lampe torche et un morceau de tissu tâché de sang. Plus loin, une page de journal déchirée... Des traces de pas mènent vers l’intérieur de l’île. Que faire ? Suivre les traces… ou chercher d’autres indices ?", dark=False)
        plage.add_item("lampe", "Une lampe torche usée mais toujours fonctionnelle, utile pour éclairer les endroits sombres.", 0.02)
        plage.add_item("page_journal", "Une page de journal déchirée avec un message mystérieux", 0.01)
        self.rooms.append(plage)

        phare = Room("Phare", " montez au sommet du phare. La vue est imprenable, mais l’atmosphère est lourde, chargée de mystère. Le vent souffle fort, et au loin, vous apercevez la silhouette du hangar. Allumer le phare serait utile pour signaler votre position à vos alliés, mais une pièce semble manquante.", dark=False)
        self.rooms.append(phare)
        porte_phare = Door(phare, locked=True, required_key="cle_phare",
                   description="La porte rouillée du vieux phare")
        phare.broken = True  # Le mécanisme du phare est cassé au début

        entrée = Room("Entrée du hangar", "parvenez dans un vieil hangar qui semble avoir été réquisitionné par les forces soviétiques. L’atmosphère est mystérieuse et légèrement inquiétante… Dans l’entrée, pas de meubles, seulement une horloge obsolète et une forte odeur d’huile de moteur. Vous apercevez une porte qui mène vers une autre pièce du hangar.", dark=False)
        self.rooms.append(entrée)

        cave = Room("Cave", "descendez dans une cave sombre et humide. Des caisses en bois empilées jusqu’au plafond dégagent une odeur de moisi. Au fond, une vieille moto soviétique est partiellement recouverte d’une bâche poussiéreuse.Une section du mur semble légèrement décolorée près des caisses. Sur une étagère, des outils rouillés et des pièces détachées sont éparpillés.", dark=True)
        cave.add_item("dossier", "Un dossier en cuir contenant des documents confidentiels sur des opérations militaire.", 0.4)
        self.rooms.append(cave)
        porte_cave = Door(cave, locked=True, required_key="cle_mysterieuse", 
                  description="Une lourde porte métallique menant à la cave")

        bureau = Room("Bureau", "pénétrez dans un bureau. Un aigle rouge en métal domine la pièce, ses ailes déployées sur un dossier poussiéreux. Sous un tiroir qui grince, quelque chose brille. Un carnet de bord traîne, rempli de noms barrés et de dates effacées à la hâte. Que faire ?", dark=False)
        bureau.add_item("carnet_bord", "Un carnet de bord rempli de noms barrés et de dates effacées à la hâte.", 0.3)
        bureau.add_item("cle_mysterieuse", "Une clé en métal rouillé, peut être utilisée pour ouvrir une porte.", 0.015)
        bureau.add_item("montre ", "Une montre étincelante ancienne avec un cadran en or.", 0.1)
        self.rooms.append(bureau)

        couloir = Room("Couloir", "arrivez dans un long couloir faiblement éclairé s’étire devant vous, bordé de portes closes. L’air est lourd, chargé d’une odeur de renfermé et de métal froid. Des éclats de voix lointaines résonnent, mêlés à des bruits mécaniques sourds. Au bout du couloir, un bruit sourd se fait entendre.", dark=False)
        self.rooms.append(couloir)

        atelier = Room("Atelier", "parvenez dans l’Atelier. L’air est lourd, chargé d’huile et de poussière. Des impacts de balles jonchent le toit. Au centre de la pièce, l’épave d’un avion, le Lockheed Electra, se dresse comme un oiseau blessé avec ses ailes déchirées.Près de l’aile brisée, un morceau de métal brille faiblement, comme arrachée à la hâte. Sa forme évoque une pièce de mécanisme… Il serait judicieux de la prendre avec vous, qui sait, peut-être est-ce utile pour la suite ? Où aller ensuite ?", dark=False)
        atelier.add_item("piece_mecanique", "Une petite pièce mécanique complexe probablement un composant d'une machine plus grande.", 2.3)
        self.rooms.append(atelier)

        salle_des_cartes = Room("Salle des cartes", " découvrez une salle des cartes. Des cartes maritimes anciennes sont étalées sur une grande table en bois, certaines annotées de notes manuscrites. Un projecteur poussiéreux est braqué sur un mur, affichant des images floues d’une île inconnue. Des instruments de navigation, tels qu’un compas et un sextant, reposent à côté d’un journal de bord ouvert, révélant des entrées récentes parlant de mouvements suspects autour de l’île.", dark=False)
        salle_des_cartes.add_item("carte", "Une carte décrivant l'île et ses environs.", 0.2)
        self.rooms.append(salle_des_cartes)

        chambre = Room("Chambre", "entrez dans une chambre spartiate. Un lit métallique est fixé au mur, recouvert d’une couverture usée. Une petite table de chevet porte une lampe à huile vacillante. Une armoire métallique occupe un angle de la pièce, son miroir légèrement terni. Sur le mur, une photo jaunie montre un groupe de soldats souriants.", dark=False)
        chambre.add_item("miroir", "Un miroir compact avec un cadre en argent, parfait pour se recoiffer ou envoyer des signaux lumineux.", 0.35)
        self.rooms.append(chambre)
        chambre.add_container(
            "armoire",
            "Une armoire métallique militaire standard",
            items={
            "desinfectant": {
                    'description': "Un flacon de désinfectant militaire (soigne 40 PV)",
                    'weight': 0.2
                },
                "bandages": {
                    'description': "Des bandages stériles enroulés",
                    'weight': 0.1
                }
            }
        )

        # Pas verrouillée, pas ouverte
        chambre.containers["armoire"]['locked'] = False
        chambre.containers["armoire"]['opened'] = False

        salle_radio = Room("Salle radio", "pénétrez dans une salle radio. Des équipements de communication anciens occupent la pièce, avec des câbles emmêlés et des écrans clignotants. Une grande antenne est installée près d’une fenêtre, pointant vers le ciel. Sur un bureau, des documents sont éparpillés, révélant des messages codés et des fréquences radio. Une carte de l’île est épinglée au mur, marquée de plusieurs points stratégiques.", dark=False)
        salle_radio.add_item("cle_phare", "Une clé en laiton ornée, probablement utilisée pour accéder au phare.", 0.05)
        self.rooms.append(salle_radio)

        passage = Room("Passage secret", "découvrez un passage secret. Obscur, et l’air y est humide et frais. Des murs de pierre brute entourent un chemin étroit qui semble mener plus profondément sous l’île. Des échos lointains résonnent, mêlés à des gouttes d’eau tombant du plafond. Au bout du passage, une lueur indique une sortie ou peut-être une autre pièce cachée.", dark=True)
        self.rooms.append(passage)

        # Create exits for rooms

        plage.exits = {"N" : None, "E" : entrée, "S" : None, "O" : porte_phare, "U" : None, "D" : None}
        phare.exits = {"N" : None, "E" : plage, "S" : None, "O" : None, "U" : None, "D" : None}
        entrée.exits = {"N" : None, "E" : bureau, "S" : None, "O" : plage, "U" : None, "D" : None}
        bureau.exits = {"N" : salle_des_cartes, "E" : couloir, "S" : atelier, "O" : entrée, "U" : None, "D" : None}
        couloir.exits = {"N" : salle_radio, "E" : chambre, "S" : None, "O" : bureau, "U" : None, "D" : porte_cave}
        cave.exits = {"N" : None, "E" : None, "S" : None, "O" : passage, "U" : couloir, "D" : None}
        atelier.exits = {"N" : bureau, "E" : None, "S" : None, "O" : None, "U" : None, "D" : None}
        salle_des_cartes.exits = {"N" : None, "E" : salle_radio, "S" : bureau, "O" : None, "U" : None, "D" : None}
        salle_radio.exits = {"N" : None, "E" : None, "S" : couloir, "O" : salle_des_cartes, "U" : None, "D" : None}
        chambre.exits = {"N" : None, "E" : None, "S" : None, "O" : couloir, "U" : None, "D" : None}
        passage.exits = {"N" : None, "E" : phare, "S" : None, "O" : None, "U" : None, "D" : None}

        # Create pnjs
        amelie = Character(
            "amelie", 
            "Amelia Earhart, l'aviatrice disparue, enfermée dans la cave.",
            cave,  # AMELIE DANS LA CAVE !
            [
                "Ils m'ont enfermée ici après le crash...",
                "Le passage secret derrière les caisses... Je l'ai creusé.",
                "J'ai caché des documents vitaux dans le dossier.",
                "Les rats... ils gardent quelque chose...",
                "L'officier dort parfois... c'est notre chance."
            ],
            roaming=False,  # Prisonnière
            prisoner=True
        )

        # DEUX RATS DANS LA CAVE
        rat_gris = Character(
            "rat",
            "Un gros rat gris aux yeux rouges brillants.",
            cave,
            [
                "*Couinement menaçant*",
                "*Montre les dents*",
                "*Gratte furieusement le sol*",
                "*Semble garder quelque chose*"
            ],
            roaming=True
        )

        rat_noir = Character(
            "rat_noir",
            "Un rat noir rapide et furtif.",
            cave,
            [
            "*File entre vos pieds*",
                "*Disparaît dans un trou du mur*",
                "*Tient un objet métallique dans sa gueule*",
                "*Observe Amelia avec méfiance*"
            ],
            roaming=True
        )


        # OFFICIER QUI DORT DANS LA CHAMBRE
        officier_dort = Character(
            "officier",
            "Un officier soviétique endormi sur le lit.",
            chambre,
            [
                "*ronfle bruyamment*",
                "*murmure dans son sommeil*",
                "...les plans... dans le coffre...",
                "Amelia... ne doit pas... s'échapper..."
            ],
            roaming=False  # Il dort
        )

        # OFFICIERS QUI ARRIVENT DANS LE COULOIR
        officier_patrouille1 = Character(
            "gardien",
            "Un garde soviétique en patrouille.",
            couloir,
            [
                "Rien à signaler.",
                "Le prisonnier est toujours en cave ?",
                "Le commandant veut un rapport à minuit.",
                "*Inspecte les portes*"
            ],
            roaming=True
        )

        officier_patrouille2 = Character(
            "soldat",
            "Un jeune soldat soviétique nerveux.",
            couloir,
            [
                "J'ai entendu des bruits en bas...",
                "Ces rats dans la cave sont énormes !",
                "Le prisonnier américain... elle murmure des choses.",
                "Je déteste cette affectation."
            ],
            roaming=True
        )

        cave.add_character(amelie)
        cave.add_character(rat_gris)
        cave.add_character(rat_noir)
        couloir.add_character(officier_patrouille1)
        couloir.add_character(officier_patrouille2)
        chambre.add_character(officier_dort)

        # Setup player and starting room

        self.player = Player(input("\nEntrez votre nom: "))
        self.player.current_room = plage # Starting room
        self._setup_quests()


    def _setup_quests(self):
        """Initialize all quests."""
        print("\n" + "="*60)
        print("🎮 SYSTÈME DE QUÊTES INITIALISÉ")
        print("="*60)
        
        # 1. QUÊTE OBJET : TROUVER LE MIROIR
        quest_miroir = Quest(
            title="Miroir Miroir",
            description="Trouvez le miroir dans la chambre.",
            objectives=[
                "Trouver le miroir",
                "Prendre le miroir"
            ],
            reward="Vision claire dans l'obscurité"
        )

        # 2. QUÊTE DÉPLACEMENT : ARRIVER AU PHARE
        quest_phare = Quest(
            title="La Lumière du Phare",
            description="Atteignez le phare pour avoir une vue sur l'île.",
            objectives=[
                "Trouver le chemin vers le phare",
                "Arriver au phare"
            ],
            reward="Carte détaillée de l'île"
        )

        # 3. QUÊTE INTERACTION : INTERAGIR AVEC AMÉLIA
        quest_amelia = Quest(
            title="Aide-moi !",
            description="Amélia est prisonnière dans la cave. Aidez-la à s'échapper.",
            objectives=[
                "Trouver Amélia dans la cave",
                "Parler avec Amélia",
                "Utiliser la lampe pour éclairer la cave",
                "Libérer Amélia"
            ],
            reward="Clé du passage secret"
        )

        self.player.quest_manager.add_quest(quest_miroir)
        self.player.quest_manager.add_quest(quest_phare)
        self.player.quest_manager.add_quest(quest_amelia)



    # Play the game
    def play(self):
        self.setup()
        self.print_welcome()
    
        while not self.finished:
            self.turn_count += 1

            if hasattr(self.player, 'victory') and self.player.victory:
                print("\n" + "="*60)
                print("🎉🎉🎉 FÉLICITATIONS ! VOUS AVEZ GAGNÉ ! 🎉🎉🎉")
                print("="*60)
                print("\n🏆 SCÉNARIO GAGNANT COMPLET :")
                print("   1. ✅ Vous avez trouvé la pièce mécanique")
                print("   2. ✅ Vous avez réparé le mécanisme du phare")
                print("   3. ✅ Vous avez utilisé le miroir pour envoyer un signal")
                print("\n🚢 Un bateau de sauvetage arrive pour vous secourir !")
                print("🕒 Temps total: " + str(self.turn_count) + " tours")
                print("👣 Déplacements: " + str(self.player.move_count))
                print("\n" + "🏁 FIN DU JEU - VOUS ÊTES SAUVÉ ! 🏁")
                print("="*60)
                
                self.finished = True 
                break
        
            # Afficher l'état d'alerte
            if self.alert_level > 0 and DEBUG:
                alert_msgs = ["Calme", "Méfiant", "Alerte", "Chasse !"]
                alert_index = int(self.alert_level)
                print(f"[⚠️ Alerte: {alert_msgs[alert_index]}]")

            # ----- L'INFECTION (PEUT TUER) -----
            if self.player.update_infection():
                print("\n" + "💀"*40)
                print("GAME OVER - Vous êtes mort d'infection")
                print("💀"*40)
                self.finished = True
                break
        
                # ----- AFFICHER COMPTE À REBOURS INFECTION -----
            if hasattr(self.player, 'bitten_by_rat') and self.player.bitten_by_rat:
                if not hasattr(self.player, 'infected') or not self.player.infected:
                    print(f"\n[🩸 INFECTION: {self.player.bite_timer} tours avant mort]")
                else:
                    print(f"\n[💀 INFECTION ACTIVE: {self.player.health} PV]")

            # Gérer les PNJs et l'alerte
            self.update_npcs_and_alert()    
        
            # Get the command from the player
            self.process_command(input("> "))
    
        return None

    def update_npcs_and_alert(self):
        """Met à jour les PNJs et le niveau d'alerte."""
        # Déplacer les PNJs aléatoirement
        for room in self.rooms:
            for character in list(room.characters.values()):
                result = character.move(self.player)
                if result :
                    print(result)

        # Augmenter l'alerte si le joueur fait du bruit dans la cave
        if self.player.current_room.name == "Cave":
            # Certaines actions font plus de bruit
            if not hasattr(self, '_alert_float'):
                self._alert_float = 0.0

            self._alert_float += 0.1
            self.alert_level = min(3, int(self._alert_float))
        
            # Si alerte élevée, les officiers viennent vérifier
            if self.alert_level >= 2 and self.turn_count % 5 == 0:
                # self.send_guards_to_check()
                pass

    # Process the command entered by the player
    def process_command(self, command_string) -> None:

        # Ignore empty commands (just Enter key)
        if not command_string.strip():
            return

        # Split the command string into a list of words
        list_of_words = command_string.split(" ")

        command_word = list_of_words[0]

        # If the command is not recognized, print an error message
        if command_word not in self.commands.keys():
            print(f"\nCommande '{command_word}' non reconnue. Entrez 'help' pour voir la liste des commandes disponibles.\n")
        # If the command is recognized, execute it
        else:
            command = self.commands[command_word]
            command.action(self, list_of_words, command.number_of_parameters)

    # Print the welcome message
    def print_welcome(self):
        print(f"\nBienvenue {self.player.name} dans ce jeu d'aventure !")
        print("Entrez 'help' si vous avez besoin d'aide.")
        #
        print(self.player.current_room.get_long_description())
    

def main():
    # Create a game object and play the game
    Game().play()
    

if __name__ == "__main__":
    main()

