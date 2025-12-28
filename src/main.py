import tkinter as tk
import threading
import random
import time
from PIL import Image, ImageTk  # Pour gérer images avec transparence

# --- Environnement ---
class Environment:
    def __init__(self):
        self.rooms = {"A": "Dirty", "B": "Dirty"}
        self.lock = threading.Lock()

    def get_state(self):
        with self.lock:
            return self.rooms.copy()

    def clean_room(self, room):
        with self.lock:
            self.rooms[room] = "Clean"

    def make_dirty_randomly(self, gui=None):
        """Rend une pièce sale aléatoirement toutes les 15-30 secondes"""
        while True:
            time.sleep(random.randint(15, 30))
            room = random.choice(["A", "B"])
            with self.lock:
                self.rooms[room] = "Dirty"
                print(f"⚠️ La pièce {room} est maintenant sale !")
            if gui:
                gui.update_room(room)  # met à jour l'image directement

# --- Agent Reflex Simple ---
class SimpleReflexVacuumAgent:
    def __init__(self, env, gui):
        self.env = env
        self.gui = gui
        self.current_room = "A"

    def move_agent(self, target_room):
        """Animation fluide de l'agent avec image"""
        start_x = self.gui.room_coords[self.current_room][0] + 50
        end_x = self.gui.room_coords[target_room][0] + 50
        y = self.gui.agent_y
        steps = 30
        dx = (end_x - start_x) / steps

        for i in range(steps):
            self.gui.canvas.coords(
                self.gui.agent,
                start_x + dx*i,
                y
            )
            self.gui.root.update()
            time.sleep(0.03)  # vitesse de déplacement

        self.current_room = target_room

    def perceive_and_act(self):
        state = self.env.get_state()
        room_a = state["A"]
        room_b = state["B"]

        if room_a == "Dirty" and self.current_room != "A":
            self.move_agent("A")
            self.env.clean_room("A")
            self.gui.update_room("A")
        elif room_b == "Dirty" and self.current_room != "B":
            self.move_agent("B")
            self.env.clean_room("B")
            self.gui.update_room("B")

# --- GUI ---
class VacuumGUI:
    def __init__(self, env):
        self.env = env
        self.root = tk.Tk()
        self.root.title("Simulation Aspirateur (Agent intelligent)")

        self.canvas = tk.Canvas(self.root, width=500, height=200)
        self.canvas.pack()

        # Coordonnées des pièces
        self.room_coords = {
            "A": (50, 50, 150, 150),
            "B": (300, 50, 400, 150)
        }

        # Charger les images
        self.img_vacuum = ImageTk.PhotoImage(Image.open("assets/vacuum.png").resize((40,40)))
        self.img_clean = ImageTk.PhotoImage(Image.open("assets/room_clean.png").resize((100,100)))
        self.img_dirty = ImageTk.PhotoImage(Image.open("assets/room_dirty.png").resize((100,100)))

        # Dessiner les pièces avec images
        self.rooms_img = {}
        for name, coords in self.room_coords.items():
            self.rooms_img[name] = self.canvas.create_image(
                (coords[0]+coords[2])//2,
                (coords[1]+coords[3])//2,
                image=self.img_dirty
            )
            self.canvas.create_text(
                (coords[0]+coords[2])//2, coords[1]-10, text=f"Room {name}"
            )

        # Ajouter l'agent
        self.agent_y = 100
        self.agent = self.canvas.create_image(100, self.agent_y, image=self.img_vacuum)

        # Logique agent
        self.agent_logic = SimpleReflexVacuumAgent(env, self)

        # Thread simulation agent
        threading.Thread(target=self.run_simulation, daemon=True).start()
        # Thread salissure automatique
        threading.Thread(target=self.env.make_dirty_randomly, daemon=True).start()

        self.root.mainloop()

    def update_room(self, room):
        """Met à jour l'image de la pièce selon son état"""
        if self.env.get_state()[room] == "Clean":
            self.canvas.itemconfig(self.rooms_img[room], image=self.img_clean)
        else:
            self.canvas.itemconfig(self.rooms_img[room], image=self.img_dirty)
        self.root.update()

    def run_simulation(self):
        while True:
            state = self.env.get_state()
            if "Dirty" in state.values():
                self.agent_logic.perceive_and_act()
            else:
                print("✅ Toutes les pièces sont propres. En attente d'une salissure...")
                time.sleep(1)

# --- Main ---
if __name__ == "__main__":
    env = Environment()
    VacuumGUI(env)
