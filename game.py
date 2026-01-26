# game.py - Version avec images

import sys
if sys.platform == "darwin":  # macOS
    import os
    os.environ['TK_SILENCE_DEPRECATION'] = '1'

import tkinter as tk
from tkinter import ttk, simpledialog
from pathlib import Path

# Import modules
from room import Room
from player import Player
from command import Command
from actions import Actions
from door import Door
from character import Character
from quest import Quest, QuestManager

DEBUG = True


class _StdoutRedirector:
    """Redirect sys.stdout writes into a Tkinter Text widget."""
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, msg):
        """Write message to the Text widget."""
        if msg:
            self.text_widget.configure(state="normal")
            self.text_widget.insert("end", msg)
            self.text_widget.see("end")
            self.text_widget.configure(state="disabled")

    def flush(self):
        """Flush method required by sys.stdout interface."""


class GameGUI(tk.Tk):
    """Tkinter GUI for the text-based adventure game."""
    
    IMAGE_WIDTH = 700
    IMAGE_HEIGHT = 500
    
    def __init__(self):
        super().__init__()
        self.title("TBA - Aventure Soviétique")
        self.geometry("1200x800")
        self.minsize(1100, 750)
        
        # Underlying game logic instance
        self.game = Game()
        
        # Ask player name via dialog
        name = simpledialog.askstring("Nom", "Entrez votre nom:", parent=self)
        if not name:
            name = "Joueur"
        
        # Setup game with the player name
        self.game.setup(player_name=name)
        
        # Build UI layers
        self._build_layout()
        
        # Redirect stdout
        self.original_stdout = sys.stdout
        sys.stdout = _StdoutRedirector(self.text_output)
        
        # Print welcome text
        self._print_welcome()
        
        # Load initial room image
        self._update_room_image()
        
        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _build_layout(self):
        """Build the Tkinter GUI layout."""
        # Configure main grid: 3 rows (Image, Terminal, Controls)
        self.grid_rowconfigure(0, weight=0)  # Image fixed height
        self.grid_rowconfigure(1, weight=1)  # Terminal expands
        self.grid_rowconfigure(2, weight=0)  # Controls fixed
        self.grid_columnconfigure(0, weight=1)
        
        # Top frame for image
        top_frame = ttk.Frame(self)
        top_frame.grid(row=0, column=0, sticky="nsew", padx=6, pady=(6,3))
        top_frame.grid_columnconfigure(0, weight=1)
        
        # Image canvas
        image_frame = ttk.Frame(top_frame, width=self.IMAGE_WIDTH, height=self.IMAGE_HEIGHT)
        image_frame.grid(row=0, column=0, sticky="n")
        image_frame.grid_propagate(False)
        
        self.canvas = tk.Canvas(image_frame,
                               width=self.IMAGE_WIDTH,
                               height=self.IMAGE_HEIGHT,
                               bg="#222")
        self.canvas.pack(fill="both", expand=True)
        self._image_ref = None
        
        # Terminal output area
        mid_frame = ttk.Frame(self)
        mid_frame.grid(row=1, column=0, sticky="nsew", padx=6, pady=3)
        mid_frame.grid_rowconfigure(0, weight=1)
        mid_frame.grid_columnconfigure(0, weight=1)
        
        scrollbar = ttk.Scrollbar(mid_frame, orient="vertical")
        self.text_output = tk.Text(mid_frame,
                                  wrap="word",
                                  yscrollcommand=scrollbar.set,
                                  state="disabled",
                                  bg="#111", fg="#eee",
                                  font=("Courier", 10))
        scrollbar.config(command=self.text_output.yview)
        self.text_output.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Bottom frame for controls
        bottom_frame = ttk.Frame(self)
        bottom_frame.grid(row=2, column=0, sticky="ew", padx=6, pady=(3,6))
        bottom_frame.grid_columnconfigure(0, weight=1)
        
        # Entry area
        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(bottom_frame, textvariable=self.entry_var)
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.entry.bind("<Return>", self._on_enter)
        self.entry.focus_set()
        
        # Send button
        ttk.Button(bottom_frame, text="Envoyer", 
                  command=lambda: self._send_command(self.entry_var.get())).grid(row=0, column=1)
        
        # Button panels
        button_frame = ttk.Frame(bottom_frame)
        button_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(5,0))

        button_frame.grid_columnconfigure(0, weight=0)  
        button_frame.grid_columnconfigure(1, weight=0) 
        button_frame.grid_columnconfigure(2, weight=0)  
        button_frame.grid_columnconfigure(3, weight=1)
        
        # Movement buttons
        move_frame = ttk.LabelFrame(button_frame, text="Déplacements")
        move_frame.grid(row=0, column=0, sticky="w", padx=(0,10))
        
        # Grid for movement buttons
        tk.Button(move_frame, text="N", width=5,
                 command=lambda: self._send_command("go N")).grid(row=0, column=1, padx=2, pady=2)
        tk.Button(move_frame, text="S", width=5,
                 command=lambda: self._send_command("go S")).grid(row=2, column=1, padx=2, pady=2)
        tk.Button(move_frame, text="E", width=5,
                 command=lambda: self._send_command("go E")).grid(row=1, column=2, padx=2, pady=2)
        tk.Button(move_frame, text="O", width=5,
                 command=lambda: self._send_command("go O")).grid(row=1, column=0, padx=2, pady=2)
        tk.Button(move_frame, text="U", width=5,
                 command=lambda: self._send_command("go U")).grid(row=0, column=2, padx=2, pady=2)
        tk.Button(move_frame, text="D", width=5,
                 command=lambda: self._send_command("go D")).grid(row=2, column=2, padx=2, pady=2)
        
        # Action buttons
        action_frame = ttk.LabelFrame(button_frame, text="Actions")
        action_frame.grid(row=0, column=1, sticky="w", padx=(0,10))
        
        actions = [
            ("Aide", "help"),
            ("Inventaire", "inventory"),
            ("Historique", "history"),
            ("Retour", "back"),
            ("Quêtes", "quests"),
            ("Examiner", "look"),
            ("Santé", "sante"),
            ("Statut", "status"),
            ("Activer quête", "activate"),
        ]
        
        for i, (text, cmd) in enumerate(actions):
            if cmd == "activate":
                tk.Button(action_frame, text=text, width=10,
                        command=lambda: self._show_param_dialog("activate")).grid(row=i//3, column=i%3, padx=2, pady=2)
            else:
                tk.Button(action_frame, text=text, width=10,
                        command=lambda c=cmd: self._send_command(c)).grid(row=i//3, column=i%3, padx=2, pady=2)
        
        # Object interaction buttons
        obj_frame = ttk.LabelFrame(button_frame, text="Interactions")
        obj_frame.grid(row=0, column=2, sticky="w")
        
        obj_actions = [
            ("Prendre", "take"),
            ("Utiliser", "use"),
            ("Déposer", "drop"),
            ("Ouvrir", "open"),
            ("Parler", "talk"),
            ("Libérer", "free")
        ]
        
        for i, (text, cmd) in enumerate(obj_actions):
            btn = tk.Button(obj_frame, text=text, width=8,
                          command=lambda c=cmd: self._show_param_dialog(c))
            btn.grid(row=i//2, column=i%2, padx=2, pady=2)

        quit_frame = ttk.Frame(button_frame)
        quit_frame.grid(row=0, column=3, sticky="w", padx=(10,0))

        quit_btn = tk.Button(quit_frame,
                            text="🚪 QUITTER",
                            command=lambda: self._send_command("quit"),
                            width=12,
                            height=3,
                            bg="#d9534f",  # Rouge
                            fg="black",    # Changé de "white" à "black"
                            font=("Arial", 11, "bold"),
                            relief="raised")
        quit_btn.pack(side="left", padx=(0, 10))  # side="left" au lieu de "right"

        def on_hover(e):
            quit_btn.config(bg="#c9302c")

        def off_hover(e):
            quit_btn.config(bg="#d9534f")

        quit_btn.bind("<Enter>", on_hover)
        quit_btn.bind("<Leave>", off_hover)

    
    def _show_param_dialog(self, command):
        """Show dialog for commands that need parameters."""
        param = simpledialog.askstring("Paramètre", 
                                      f"Entrez le paramètre pour '{command}':",
                                      parent=self)
        if param:
            self._send_command(f"{command} {param}")
    
    def _update_room_image(self):
        """Update the canvas image based on the current room."""
        if not self.game.player or not self.game.player.current_room:
            return
        
        room = self.game.player.current_room
        room_name = room.name.lower().replace(" ", "_")
        
        # Map room names to image files
        room_images = {
            "plage": "beach.png",
            "phare": "lighthouse.png",
            "entrée_du_hangar": "hangar.png",
            "cave": "cave.png",
            "bureau": "office.png",
            "couloir": "corridor.png",
            "atelier": "workshop.png",
            "salle_des_cartes": "map_room.png",
            "chambre": "bedroom.png",
            "salle_radio": "radio_room.png",
            "passage_secret": "secret_passage.png"
        }
        
        # Try to get image file
        image_file = room_images.get(room_name, "default.png")
        assets_dir = Path(__file__).parent / 'assets'

        image_path = None
        possible_extensions = ['.png', '.jpg', '.jpeg', '.gif', '.bmp']

        if image_file:
            # Si le fichier a déjà une extension
            image_path = assets_dir / image_file
            if not image_path.exists():
                # Essayer sans l'extension spécifiée
                name_without_ext = Path(image_file).stem
                for ext in possible_extensions:
                    test_path = assets_dir / (name_without_ext + ext)
                    if test_path.exists():
                        image_path = test_path
                        break
    
        # Si pas trouvé, chercher par nom de salle
        if image_path is None or not image_path.exists():
            for ext in possible_extensions:
                test_path = assets_dir / (room_name.replace(" ", "_") + ext)
                if test_path.exists():
                    image_path = test_path
                    break
    
        # Clear canvas
        self.canvas.delete("all")
    
        # Try to load image
        try:
            if image_path and image_path.exists():
                self._image_ref = tk.PhotoImage(file=str(image_path))
                self.canvas.create_image(self.IMAGE_WIDTH/2, self.IMAGE_HEIGHT/2,
                                        image=self._image_ref)
            
                # Ajouter un overlay avec le nom de la salle
                self.canvas.create_rectangle(0, 0, self.IMAGE_WIDTH, 40, 
                                            fill="black", stipple="gray50")
                self.canvas.create_text(10, 20, text=room.name, 
                                        anchor="w", fill="white",
                                        font=("Arial", 16, "bold"))
                return
        except Exception as e:
            print(f"[DEBUG] Erreur chargement image {image_path}: {e}")
    
        # Fallback: draw text representation
        self.canvas.create_rectangle(0, 0, self.IMAGE_WIDTH, self.IMAGE_HEIGHT,
                                    fill="#222", outline="#444")
    
        # Room name in big
        self.canvas.create_text(self.IMAGE_WIDTH/2, 50,
                            text=room.name, fill="white",
                            font=("Arial", 24, "bold"))
    
        # Room description
        desc_words = room.description.split()
        lines = []
        current_line = []
    
        for word in desc_words:
            current_line.append(word)
            if len(" ".join(current_line)) > 50:
                lines.append(" ".join(current_line[:-1]))
                current_line = [word]
    
        if current_line:
            lines.append(" ".join(current_line))
    
        y_pos = 100
        for i, line in enumerate(lines[:8]):  # Max 8 lignes
            self.canvas.create_text(self.IMAGE_WIDTH/2, y_pos + (i * 25),
                                text=line, fill="#ccc",
                                font=("Arial", 12), width=self.IMAGE_WIDTH-40)
    
        # Exits
        exits = [d for d in room.exits if room.exits[d]]
        if exits:
            exits_text = "Sorties: " + ", ".join(exits)
            self.canvas.create_text(self.IMAGE_WIDTH/2, self.IMAGE_HEIGHT-30,
                                text=exits_text, fill="#aaa",
                                font=("Arial", 14, "bold"))
    
    def _print_welcome(self):
        """Print welcome message."""
        welcome = f"""
{'='*60}
BIENVENUE {self.game.player.name.upper()} DANS L'AVENTURE SOVIÉTIQUE !
{'='*60}

Vous êtes sur une île mystérieuse pendant la Guerre Froide.
Amelia Earhart est prisonnière quelque part...
Trouvez-la et échappez-vous !

📋 Utilisez les boutons ou tapez des commandes dans le champ ci-dessous.
{'='*60}
"""
        print(welcome)
        print(self.game.player.current_room.get_long_description())
    
    def _on_enter(self, _event=None):
        """Handle Enter key press."""
        value = self.entry_var.get().strip()
        if value:
            self._send_command(value)
        self.entry_var.set("")
    
    def _send_command(self, command):
        """Send command to game engine."""
        if not command.strip():
            return
    
        # Echo the command
        print(f"> {command}\n")
    
        # Process the command
        self.game.process_command(command)

        # Update NPCs and alert level
        self.game.update_npcs_and_alert()
        # Afficher l'état de santé (pour debug)
        player = self.game.player
        if hasattr(player, 'health'):
            print(f"❤️  Santé: {player.health}/100")
        
    
        # Mettre à jour l'infection
        player_died = False
        if hasattr(self.game.player, 'update_infection'):
            player_died = self.game.player.update_infection()
        
            if player_died:
                self.game.finished = True

        # Update room image
        self._update_room_image()

        # Vérifier si la santé est à 0
        if hasattr(player, 'health') and player.health <= 0:
            self.game.finished = True
            print("\n" + "="*60)
            print("💀 GAME OVER - Vous êtes mort !")
            print("💀"*60)
    
        # Si le joueur a gagné
        if hasattr(player, 'victory') and player.victory:
            self.game.finished = True
    
        # Check if game is finished
        if self.game.finished:
            self.entry.configure(state="disabled")
        
            # Afficher le bon message selon le cas
            if hasattr(player, 'health') and player.health <= 0:
                print("\n" + "="*60)
                print("💀 GAME OVER - VOUS ÊTES MORT")
                print("="*60)
            elif hasattr(player, 'victory') and player.victory:
                print("\n" + "="*60)
                print("🎉🎉🎉 FÉLICITATIONS ! VOUS AVEZ GAGNÉ ! 🎉🎉🎉")
                print("="*60)
            else:
                print("\n" + "="*60)
                print("Jeu terminé. Fermez la fenêtre.")
                print("="*60)
    
        # Auto-scroll to bottom
        self.text_output.see("end")
    
    def _on_close(self):
        """Handle window close."""
        sys.stdout = self.original_stdout
        self.destroy()


class Game:
    """The Game class manages the overall game state and flow."""

    def __init__(self):
        self.finished = False
        self.rooms = []
        self.commands = {}
        self.player = None
        self.history = []
        self.alert_level = 0
        self.turn_count = 0
    
    def setup(self, player_name=None):
        """Initialize the game."""
        # Setup commands first
        self._setup_commands()
        # Setup rooms
        self._setup_rooms()
        # Setup player
        self._setup_player(player_name)
        # Setup quests
        self._setup_quests()
    
    def _setup_commands(self):
        """Initialize all game commands."""
        self.commands["help"] = Command("help", " : afficher cette aide", Actions.help, 0)
        self.commands["quit"] = Command("quit", " : quitter le jeu", Actions.quit, 0)
        self.commands["go"] = Command("go", " <direction> : se déplacer (N, S, E, O, U, D)", Actions.go, 1)
        self.commands["history"] = Command("history", " : afficher l'historique des déplacements", Actions.history, 0)
        self.commands["back"] = Command("back", " : revenir à la pièce précédente", Actions.back, 0)
        self.commands["inventory"] = Command("inventory", " : afficher l'inventaire du joueur", Actions.inventory, 0)
        self.commands["look"] = Command("look", " : examiner la pièce actuelle", Actions.look, 0)
        self.commands["take"] = Command("take", " <item> : prendre un objet", Actions.take, 1)
        self.commands["drop"] = Command("drop", " <item> : déposer un objet", Actions.drop, 1)
        self.commands["use"] = Command("use", " <item> : utiliser un objet", Actions.use_item, 1)
        self.commands["status"] = Command("status", " : afficher le statut du joueur", Actions.status, 0)
        self.commands["sante"] = Command("sante", " : afficher l'état de santé", Actions.health, 0)
        self.commands["open"] = Command("open", " <conteneur> : ouvrir un conteneur", Actions.open_container, 1)
        self.commands["talk"] = Command("talk", " <character> : parler à un personnage", Actions.talk, 1)
        self.commands["free"] = Command("free", " : libérer un prisonnier", Actions.free, 0)
        self.commands["quests"] = Command("quests", " : afficher la liste des quêtes", Actions.quests, 0)
        self.commands["quest"] = Command("quest", " <titre> : afficher les détails d'une quête", Actions.quest, 1)
        self.commands["activate"] = Command("activate", " <titre> : activer une quête", Actions.activate, 1)
        self.commands["rewards"] = Command("rewards", " : afficher vos récompenses", Actions.rewards, 0)
    
    def _setup_rooms(self):
        """Initialize all rooms and their exits."""
        # Création des salles
        plage = Room("Plage", "arrivez sur la plage. L’atmosphère est calme, presque trop silencieuse. Un sac militaire repose là, à moitié enterré, laissant percevoir une lampe torche et un morceau de tissu tâché de sang. Plus loin, une page de journal déchirée... Des traces de pas mènent vers l’intérieur de l’île.", dark=False)
        plage.add_item("lampe", "Une lampe torche usée mais toujours fonctionnelle", 0.02)
        plage.add_item("page_journal", "Une page de journal déchirée avec un message mystérieux", 0.01)
        self.rooms.append(plage)

        phare = Room("Phare", "montez au sommet du phare. La vue est imprenable, mais l’atmosphère est lourde, chargée de mystère. Le vent souffle fort, et au loin, vous apercevez la silhouette du hangar.", dark=False)
        self.rooms.append(phare)
        
        porte_phare = Door(phare, locked=True, required_key="cle_phare",
                          description="La porte rouillée du vieux phare")
        phare.broken = True

        entrée = Room("Entrée du hangar", "parvenez dans un vieil hangar qui semble avoir été réquisitionné par les forces soviétiques. L’atmosphère est mystérieuse et légèrement inquiétante...", dark=False)
        self.rooms.append(entrée)

        cave = Room("Cave", "descendez dans une cave sombre et humide. Des caisses en bois empilées jusqu’au plafond dégagent une odeur de moisi. Au fond, une vieille moto soviétique est partiellement recouverte d’une bâche poussiéreuse.", dark=True)
        cave.add_item("dossier", "Un dossier en cuir contenant des documents confidentiels", 0.4)
        self.rooms.append(cave)
        
        porte_cave = Door(cave, locked=True, required_key="cle_mysterieuse", 
                         description="Une lourde porte métallique menant à la cave")

        bureau = Room("Bureau", "pénétrez dans un bureau. Un aigle rouge en métal domine la pièce, ses ailes déployées sur un dossier poussiéreux.", dark=False)
        bureau.add_item("carnet_bord", "Un carnet de bord rempli de noms barrés", 0.3)
        bureau.add_item("cle_mysterieuse", "Une clé en métal rouillé", 0.015)
        bureau.add_item("montre", "Une montre étincelante ancienne", 0.1)
        self.rooms.append(bureau)

        couloir = Room("Couloir", "arrivez dans un long couloir faiblement éclairé s’étire devant vous, bordé de portes closes. L’air est lourd, chargé d’une odeur de renfermé.", dark=False)
        self.rooms.append(couloir)

        atelier = Room("Atelier", "parvenez dans l’Atelier. L’air est lourd, chargé d’huile et de poussière. Des impacts de balles jonchent le toit. Au centre, l’épave d’un avion se dresse.", dark=False)
        atelier.add_item("piece_mecanique", "Une petite pièce mécanique complexe", 2.3)
        self.rooms.append(atelier)

        salle_des_cartes = Room("Salle des cartes", "découvrez une salle des cartes. Des cartes maritimes anciennes sont étalées sur une grande table en bois.", dark=False)
        salle_des_cartes.add_item("carte", "Une carte décrivant l'île et ses environs", 0.2)
        self.rooms.append(salle_des_cartes)

        chambre = Room("Chambre", "entrez dans une chambre spartiate. Un lit métallique est fixé au mur, recouvert d’une couverture usée.", dark=False)
        chambre.add_item("miroir", "Un miroir compact avec un cadre en argent", 0.35)
        self.rooms.append(chambre)
        
        chambre.add_container(
            "armoire",
            "Une armoire métallique militaire standard",
            items={
                "desinfectant": {
                    'description': "Un flacon de désinfectant militaire",
                    'weight': 0.2
                },
                "bandages": {
                    'description': "Des bandages stériles enroulés",
                    'weight': 0.1
                }
            }
        )
        chambre.containers["armoire"]['locked'] = False
        chambre.containers["armoire"]['opened'] = False

        salle_radio = Room("Salle radio", "pénétrez dans une salle radio. Des équipements de communication anciens occupent la pièce.", dark=False)
        salle_radio.add_item("cle_phare", "Une clé en laiton ornée", 0.05)
        self.rooms.append(salle_radio)

        passage = Room("Passage secret", "découvrez un passage secret. Obscur, et l’air y est humide et frais.", dark=True)
        self.rooms.append(passage)

        # Création des sorties
        plage.exits = {"N": None, "E": entrée, "S": None, "O": porte_phare, "U": None, "D": None}
        phare.exits = {"N": None, "E": plage, "S": None, "O": None, "U": None, "D": None}
        entrée.exits = {"N": None, "E": bureau, "S": None, "O": plage, "U": None, "D": None}
        bureau.exits = {"N": salle_des_cartes, "E": couloir, "S": atelier, "O": entrée, "U": None, "D": None}
        couloir.exits = {"N": salle_radio, "E": chambre, "S": None, "O": bureau, "U": None, "D": porte_cave}
        cave.exits = {"N": None, "E": None, "S": None, "O": passage, "U": couloir, "D": None}
        atelier.exits = {"N": bureau, "E": None, "S": None, "O": None, "U": None, "D": None}
        salle_des_cartes.exits = {"N": None, "E": salle_radio, "S": bureau, "O": None, "U": None, "D": None}
        salle_radio.exits = {"N": None, "E": None, "S": couloir, "O": salle_des_cartes, "U": None, "D": None}
        chambre.exits = {"N": None, "E": None, "S": None, "O": couloir, "U": None, "D": None}
        passage.exits = {"N": None, "E": phare, "S": None, "O": None, "U": None, "D": None}

        # Création des personnages
        amelia = Character(
            "amelia", 
            "Amelia Earhart, l'aviatrice disparue",
            cave,
            [
                "Ils m'ont enfermée ici après le crash...",
                "Le passage secret derrière les caisses...",
                "J'ai caché des documents vitaux",
                "Les rats... ils gardent quelque chose..."
            ],
            roaming=False,
            prisoner=True
        )

        rat_gris = Character(
            "rat",
            "Un gros rat gris aux yeux rouges",
            cave,
            ["*Couinement menaçant*", "*Montre les dents*"],
            roaming=True
        )

        rat_noir = Character(
            "rat_noir",
            "Un rat noir rapide et furtif",
            cave,
            ["*File entre vos pieds*", "*Disparaît dans un trou*"],
            roaming=True
        )

        officier_dort = Character(
            "officier",
            "Un officier soviétique endormi",
            chambre,
            ["*ronfle bruyamment*", "*murmure dans son sommeil*"],
            roaming=False
        )


        # Ajout des personnages aux salles
        cave.add_character(amelia)
        cave.add_character(rat_gris)
        cave.add_character(rat_noir)
        chambre.add_character(officier_dort)
    
    def _setup_player(self, player_name=None):
        """Initialize the player."""
        if player_name is None:
            player_name = "Joueur"
        
        self.player = Player(player_name)
        starting_room_name = "Plage"
        starting_room = next((room for room in self.rooms if room.name == starting_room_name))
        self.player.current_room = starting_room
    
    def _setup_quests(self):
        """Initialize all quests."""
        print("\n" + "="*60)
        print("🎮 SYSTÈME DE QUÊTES INITIALISÉ")
        print("="*60)
        
        quest_miroir = Quest(
            title="Miroir Miroir",
            description="Trouvez le miroir dans la chambre.",
            objectives=["Trouver le miroir", "Prendre le miroir"],
            reward="Vision claire dans l'obscurité"
        )

        quest_phare = Quest(
            title="La Lumière du Phare",
            description="Atteignez le phare pour avoir une vue sur l'île.",
            objectives=["Trouver le chemin vers le phare", "Arriver au phare"],
            reward="Carte détaillée de l'île"
        )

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
    
    def play(self):
        """Main game loop for CLI mode."""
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
                self.finished = True
                break
            
            if self.alert_level > 0 and DEBUG:
                alert_msgs = ["Calme", "Méfiant", "Alerte", "Chasse !"]
                alert_index = min(int(self.alert_level), 3)
                print(f"[⚠️ Alerte: {alert_msgs[alert_index]}]")
            
            if hasattr(self.player, 'update_infection') and self.player.update_infection():
                print("\n" + "💀"*40)
                print("GAME OVER - Vous êtes mort d'infection")
                print("💀"*40)
                self.finished = True
                break
            
            if hasattr(self.player, 'bitten_by_rat') and self.player.bitten_by_rat:
                if not hasattr(self.player, 'infected') or not self.player.infected:
                    print(f"\n[🩸 INFECTION: {self.player.bite_timer} tours avant mort]")
                else:
                    print(f"\n[💀 INFECTION ACTIVE: {self.player.health} PV]")
            
            self.update_npcs_and_alert()
            
            self.process_command(input("> "))
    
    def update_npcs_and_alert(self):
        """Update NPCs and alert level."""
        for room in self.rooms:
            for character in list(room.characters.values()):
                result = character.move(self.player)
                if result:
                    print(result)
        
        if self.player.current_room.name == "Cave":
            if not hasattr(self, '_alert_float'):
                self._alert_float = 0.0
            self._alert_float += 0.1
            self.alert_level = min(3, int(self._alert_float))
    
    def process_command(self, command_string):
        """Process the command entered by the player."""
        if not command_string.strip():
            return
        
        list_of_words = command_string.split(" ")
        command_word = list_of_words[0]
        
        if command_word not in self.commands:
            print(f"\nCommande '{command_word}' non reconnue. Entrez 'help' pour voir la liste des commandes disponibles.\n")
        else:
            command = self.commands[command_word]
            command.action(self, list_of_words, command.number_of_parameters)
    
    def print_welcome(self):
        """Print the welcome message."""
        print(f"\nBienvenue {self.player.name} dans ce jeu d'aventure !")
        print("Entrez 'help' si vous avez besoin d'aide.")
        print(self.player.current_room.get_long_description())


def main():
    """Entry point."""
    args = sys.argv[1:]
    
    if '--cli' in args:
        # CLI mode
        print("Mode console activé...")
        game = Game()
        game.setup()
        game.play()
        return
    
    try:
        # GUI mode
        print("Lancement de l'interface graphique...")
        app = GameGUI()
        app.mainloop()
    except Exception as e:
        # Fallback to CLI
        print(f"Erreur GUI ({e}). Passage en mode console.")
        game = Game()
        game.setup()
        game.play()


if __name__ == "__main__":
    main()