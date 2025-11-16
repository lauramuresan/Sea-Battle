class GameStateClient:

    def __init__(self):
        """
        Represents the client-side game state for a 5×5 Battleship board.

        my_board:
            The player's own board.
            Values:
                0 = empty
                1 = ship placed
                2 = ship hit
                3 = missed shot

        enemy_board:
            The board representing what the player knows about the enemy.
            Values:
                0 = unknown
                2 = confirmed hit
                3 = confirmed miss

        my_turn:
            True when the server says it is this client's turn.

        game_started:
            Becomes True when server sends "game_start".
        """
        self.my_board = [[0]*5 for _ in range(5)]
        self.enemy_board = [[0]*5 for _ in range(5)]
        self.my_turn = False
        self.game_started = False

    def place_ship(self, x, y):
        """
        Places a ship at (x, y) on the player's board.
        Only allowed if:
            • coordinates are inside the 5×5 grid
            • cell is currently empty (0)
        """
        if 0 <= x < 5 and 0 <= y < 5 and self.my_board[y][x] == 0:
            self.my_board[y][x] = 1

    def mark_shot(self, board, x, y, result):
        """
        Updates a board (either my_board or enemy_board)
        based on a shot result received from the server.

        Parameters:
            board: the target board to update
            x, y: coordinates of the shot
            result: one of:
                "hit" → ship was hit → mark cell as 2
                "miss" → shot missed → mark cell as 3
                "win" → final hit that ends the game → mark as 2

        Notes:
            • Validation ensures we never access invalid coordinates.
            • 'board' can be either the player's own board or the enemy board.
        """
        if 0 <= x < 5 and 0 <= y < 5:
            if result == "hit":
                board[y][x] = 2
            elif result == "miss":
                board[y][x] = 3
            elif result == "win":
                board[y][x] = 2
