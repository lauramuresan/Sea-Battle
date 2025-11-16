package org.example.server;

import com.google.gson.JsonArray;

/**
 * Represents a player's 5x5 Battleship board.
 * Handles:
 *  - placing ships
 *  - processing shots
 *  - tracking remaining ships
 */
public class GameState {

    // Board encoding:
    // 0 = empty
    // 1 = ship present
    // 2 = ship hit
    // 3 = empty cell already shot (miss)
    private final int[][] board = new int[5][5];

    // Number of ships the player still has remaining
    private int shipsLeft = 5;

    /**
     * Places the player's ships on the board based on the JSON array received from the client.
     * Each ship entry contains:
     *   { "x": <int>, "y": <int> }
     *
     * No validation of overlapping ships is done here; every valid coordinate is set to 1.
     *
     * @param ships JSON array of ship positions
     */
    public void setShips(JsonArray ships) {
        for (var ship : ships.asList()) {
            var o = ship.getAsJsonObject();
            int x = o.get("x").getAsInt();
            int y = o.get("y").getAsInt();

            // Ensure ship coordinates fit inside the 5x5 board
            if (x >= 0 && x < 5 && y >= 0 && y < 5) {
                board[y][x] = 1; // place ship
            }
        }
    }

    /**
     * Processes a shot fired at the board.
     *
     * @param x target x coordinate
     * @param y target y coordinate
     * @return one of:
     *   "miss" → shot hits nothing
     *   "hit"  → shot hits a ship but not all ships are destroyed
     *   "win"  → this shot destroyed the last remaining ship
     */
    public String shoot(int x, int y) {

        // Out-of-bounds shots are treated as automatic misses
        if (x < 0 || x >= 5 || y < 0 || y >= 5) {
            return "miss";
        }

        // Hit an unshot ship
        if (board[y][x] == 1) {
            board[y][x] = 2; // mark as hit
            shipsLeft--;

            // Check win condition
            if (shipsLeft == 0)
                return "win";

            return "hit";
        }

        // If cell was empty and never shot before, mark as miss
        if (board[y][x] == 0)
            board[y][x] = 3;

        return "miss";
    }
}
