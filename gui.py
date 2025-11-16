import tkinter as tk
from tkinter import messagebox
from network import NetworkClient
from game import GameStateClient
import random


class BattleshipGUI:
    """
    Tkinter graphical user interface for the Battleship client.

    Responsibilities:
        • Establish connection with the server
        • Allow the user to auto-place ships
        • Draw the player's and enemy's 5×5 boards
        • Send ship placement and shot commands to the server
        • React to all server messages (turn updates, hits, misses, win/lose)
    """

    def __init__(self):
        # Networking + local game state
        self.net = NetworkClient()
        self.game = GameStateClient()

        # ─────────────────────────────────────────────────────────
        # Window setup
        # ─────────────────────────────────────────────────────────
        self.window = tk.Tk()
        self.window.title("Battleship Client - 5x5")

        # Status label on top
        self.status = tk.Label(self.window, text="Click 'Connect'.")
        self.status.pack()

        # Top button bar
        btn_frame = tk.Frame(self.window)
        btn_frame.pack()

        tk.Button(btn_frame, text="Connect", command=self.connect).pack(side=tk.LEFT)
        tk.Button(btn_frame, text="Auto Place Ships", command=self.auto_place).pack(side=tk.LEFT)

        # Save Send button as attribute so we can disable after sending ships
        self.send_btn = tk.Button(btn_frame, text="Send Placements", command=self.send_ships)
        self.send_btn.pack(side=tk.LEFT)

        # Manual refresh to force reading pending messages
        tk.Button(btn_frame, text="Refresh", command=self.force_check).pack(side=tk.LEFT)

        # ─────────────────────────────────────────────────────────
        # Boards (player + enemy)
        # ─────────────────────────────────────────────────────────

        board_frame = tk.Frame(self.window)
        board_frame.pack()

        tk.Label(board_frame, text="Your Board").grid(row=0, column=0)
        tk.Label(board_frame, text="Enemy Board").grid(row=0, column=1)

        # Canvases: each 150×150 → 5×5 cells × 30px each
        self.my_canvas = tk.Canvas(board_frame, width=150, height=150, bg="white")
        self.en_canvas = tk.Canvas(board_frame, width=150, height=150, bg="white")

        self.my_canvas.grid(row=1, column=0)
        self.en_canvas.grid(row=1, column=1)

        # User clicks enemy board to fire a shot
        self.en_canvas.bind("<Button-1>", self.shoot)

        # Initial board drawing
        self.draw()

        # Start periodic message polling
        self.check_messages()

        # Start Tk event loop
        self.window.mainloop()

    # ─────────────────────────────────────────────────────────
    # Connection handling
    # ─────────────────────────────────────────────────────────

    def connect(self):
        """Connects the client to the server (only once)."""
        if hasattr(self, 'connected') and self.connected:
            messagebox.showinfo("Info", "Already connected")
            return

        self.status.config(text="Searching for server...")

        server_ip = self.net.discover_server()
        if not server_ip:
            messagebox.showerror("Error", "No server found.")
            return

        self.net.connect(server_ip)

        if self.net.connected:
            self.status.config(text=f"Connected to {server_ip}. Place ships.")
            self.connected = True
        else:
            self.status.config(text="Connection failed")
            messagebox.showerror("Error", "Connection failed")

    # ─────────────────────────────────────────────────────────
    # Message polling
    # ─────────────────────────────────────────────────────────

    def check_messages(self):
        """
        Periodically checks for pending messages from the server.
        Called automatically every 100ms.
        """
        try:
            messages = self.net.receive_all()
            for msg in messages:
                self.process_message(msg)

        except Exception as e:
            print(f"Error checking messages: {e}")

        # Schedule next check
        self.window.after(100, self.check_messages)

    def force_check(self):
        """Manual refresh button: immediately checks for messages."""
        print("Manual refresh...")
        self.check_messages()

    # ─────────────────────────────────────────────────────────
    # Server message handling
    # ─────────────────────────────────────────────────────────

    def process_message(self, msg):
        """
        Handles all message types coming from the server:
            • ok / placements_ok
            • info (turns, game start, win/lose)
            • shot_result (hit/miss)
        """
        print("Received:", msg)

        t = msg["type"]

        if t == "ok":
            if msg["msg"] == "placements_ok":
                print("Server confirmed ship placements")

        elif t == "info":
            # Informational events from server
            text = msg["msg"]

            if text == "waiting_opponent":
                self.status.config(text="Waiting for opponent...")

            elif text == "game_start":
                self.game.game_started = True
                self.status.config(text="Game started!")

            elif text == "your_turn":
                self.game.my_turn = True
                self.status.config(text="Your turn.")

            elif text == "opponent_turn":
                self.game.my_turn = False
                self.status.config(text="Opponent's turn.")

            elif text == "you_win":
                messagebox.showinfo("Victory", "You win!")
                self.game.game_started = False

            elif text == "you_lose":
                messagebox.showinfo("Defeat", "You lost.")
                self.game.game_started = False

            elif text == "already_in_game":
                messagebox.showinfo("Info", "You are already in a game")

        elif t == "shot_result":
            # Shot hit/miss update
            x = msg["x"]
            y = msg["y"]
            result = msg["result"]
            is_self = msg["self"]

            if is_self:
                # Player fired → update enemy board
                self.game.mark_shot(self.game.enemy_board, x, y, result)
            else:
                # Opponent fired → update own board
                self.game.mark_shot(self.game.my_board, x, y, result)

            self.draw()

    # ─────────────────────────────────────────────────────────
    # Ship placement
    # ─────────────────────────────────────────────────────────

    def auto_place(self):
        """Places 5 ships randomly on the player's board."""
        # Clear board
        for y in range(5):
            for x in range(5):
                self.game.my_board[y][x] = 0

        placed = 0
        while placed < 5:
            x = random.randint(0, 4)
            y = random.randint(0, 4)
            if self.game.my_board[y][x] == 0:
                self.game.my_board[y][x] = 1
                placed += 1

        self.draw()

    def send_ships(self):
        """
        Sends the list of placed ships to the server.
        Disables the button afterward to prevent resending.
        """
        if not hasattr(self, 'connected') or not self.connected:
            messagebox.showerror("Error", "Not connected to server")
            return

        ships = []
        for y in range(5):
            for x in range(5):
                if self.game.my_board[y][x] == 1:
                    ships.append({"x": x, "y": y})

        print(f"Sending {len(ships)} ships: {ships}")

        self.net.send({
            "type": "ship_placement",
            "ships": ships
        })

        self.status.config(text="Ships sent. Waiting for opponent...")
        self.send_btn.config(state=tk.DISABLED)

    # ─────────────────────────────────────────────────────────
    # Shooting
    # ─────────────────────────────────────────────────────────

    def shoot(self, event):
        """
        Triggered when the user clicks the enemy board.
        Sends a shot request to the server only when:
            • game has started
            • it is the player's turn
        """
        if not self.game.game_started:
            messagebox.showwarning("Not started", "Game hasn't started yet!")
            return
        if not self.game.my_turn:
            messagebox.showwarning("Not your turn", "Wait for your turn!")
            return

        cell_size = 30
        x = event.x // cell_size
        y = event.y // cell_size

        if not (0 <= x < 5 and 0 <= y < 5):
            return

        print(f"Shooting at ({x}, {y})")

        self.net.send({
            "type": "shot",
            "x": x,
            "y": y
        })

    # ─────────────────────────────────────────────────────────
    # Drawing the boards
    # ─────────────────────────────────────────────────────────

    def draw(self):
        """
        Draws both 5×5 boards:
            gray  = ship
            red   = hit
            blue  = miss
            white = empty/unknown
        """
        cell_size = 30

        self.my_canvas.delete("all")
        self.en_canvas.delete("all")

        for y in range(5):
            for x in range(5):

                # Base grid cells
                self.my_canvas.create_rectangle(
                    x*cell_size, y*cell_size,
                    x*cell_size+cell_size, y*cell_size+cell_size,
                    outline="black"
                )
                self.en_canvas.create_rectangle(
                    x*cell_size, y*cell_size,
                    x*cell_size+cell_size, y*cell_size+cell_size,
                    outline="black"
                )

                # My board colors
                v = self.game.my_board[y][x]
                color = "white"
                if v == 1:
                    color = "gray"
                elif v == 2:
                    color = "red"
                elif v == 3:
                    color = "blue"

                self.my_canvas.create_rectangle(
                    x*cell_size, y*cell_size,
                    x*cell_size+cell_size, y*cell_size+cell_size,
                    fill=color, outline="black"
                )

                # Enemy board colors
                v2 = self.game.enemy_board[y][x]
                color2 = "white"
                if v2 == 2:
                    color2 = "red"
                elif v2 == 3:
                    color2 = "blue"

                self.en_canvas.create_rectangle(
                    x*cell_size, y*cell_size,
                    x*cell_size+cell_size, y*cell_size+cell_size,
                    fill=color2, outline="black"
                )
