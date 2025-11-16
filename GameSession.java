package org.example.server;

import com.google.gson.JsonObject;

import java.io.PrintWriter;
import java.util.HashMap;
import java.util.Map;

/**
 * Represents an active Battleship game session between two clients.
 * Handles:
 *  - pairing players
 *  - turn logic
 *  - shot processing
 *  - win/loss state
 *  - communication with each connected player's output stream
 */
public class GameSession {

    // Keeps track of which client belongs to which game session
    private static final Map<ClientHandler, GameSession> sessions = new HashMap<>();

    // Player 1 data
    private final ClientHandler p1;
    private final GameState s1;       // Player 1's game board
    private final PrintWriter out1;   // Player 1 output stream

    // Player 2 data
    private ClientHandler p2;
    private GameState s2;             // Player 2's game board
    private PrintWriter out2;         // Player 2 output stream

    // Player 1 always starts first
    private boolean p1Turn = true;

    // Indicates whether this session is still active
    private boolean valid = true;

    /**
     * Creates a new unpaired session. Player 1 is waiting for opponent.
     */
    public GameSession(ClientHandler p1, GameState s1, PrintWriter out1) {
        this.p1 = p1;
        this.s1 = s1;
        this.out1 = out1;
    }

    /**
     * Returns true if a client is already assigned to a session.
     */
    public static boolean isInGame(ClientHandler client) {
        return sessions.containsKey(client);
    }

    /**
     * Checks whether the session is still valid
     * (i.e., P1 has not disconnected and the game has not ended).
     */
    public boolean isValid() {
        return valid && p1 != null && out1 != null;
    }

    /**
     * Completes pairing by adding Player 2
     * and starting the game for both clients.
     */
    public void startGameWith(ClientHandler p2, GameState s2, PrintWriter out2) {
        this.p2 = p2;
        this.s2 = s2;
        this.out2 = out2;

        // Register both players into the active session list
        sessions.put(p1, this);
        sessions.put(p2, this);

        System.out.println("Game starting - P1: " + p1 + ", P2: " + p2);

        // Inform both players that the game has started
        out1.println(JsonUtil.info("game_start"));
        out2.println(JsonUtil.info("game_start"));

        // Inform P1 that they start first
        out1.println(JsonUtil.info("your_turn"));
        out2.println(JsonUtil.info("opponent_turn"));

        System.out.println("Turn messages sent");
    }

    /**
     * Processes a shot fired by one of the players.
     * Determines:
     *  - if it's the correct player's turn
     *  - whether the shot hits/misses/wins
     *  - updating turn logic
     *  - sending results to both players
     */
    public static void handleShot(ClientHandler shooter, JsonObject msg) {
        // Identify the session the shooter belongs to
        GameSession game = sessions.get(shooter);
        if (game == null) {
            System.out.println("No game session found for shooter");
            return;
        }

        boolean shooterIsP1 = (shooter == game.p1);
        boolean isP1Turn = game.p1Turn;

        // If it's not the shooter's turn, ignore
        if (shooterIsP1 != isP1Turn) {
            System.out.println("Not shooter's turn");
            return;
        }

        // Extract shot coordinates
        int x = msg.get("x").getAsInt();
        int y = msg.get("y").getAsInt();

        System.out.println("Processing shot at (" + x + ", " + y + ") from " + (shooterIsP1 ? "P1" : "P2"));

        // Determine target board and message endpoints
        GameState targetState = shooterIsP1 ? game.s2 : game.s1;
        PrintWriter shooterOut = shooterIsP1 ? game.out1 : game.out2;
        PrintWriter enemyOut = shooterIsP1 ? game.out2 : game.out1;

        // Process the shot on the opponent's board
        String result = targetState.shoot(x, y);

        System.out.println("Shot result: " + result);

        // Send result back to shooter (self=true)
        shooterOut.println(JsonUtil.shotResult(x, y, result, true));

        // Send result to opponent (self=false)
        enemyOut.println(JsonUtil.shotResult(x, y, result, false));

        // If result is "win", end game
        if (result.equals("win")) {
            shooterOut.println(JsonUtil.info("you_win"));
            enemyOut.println(JsonUtil.info("you_lose"));

            // Cleanup session
            sessions.remove(game.p1);
            sessions.remove(game.p2);
            game.valid = false;
            return;
        }

        // Switch turn
        game.p1Turn = !game.p1Turn;

        // Notify players of new turn state
        (game.p1Turn ? game.out1 : game.out2).println(JsonUtil.info("your_turn"));
        (game.p1Turn ? game.out2 : game.out1).println(JsonUtil.info("opponent_turn"));

        System.out.println("Turn switched to: " + (game.p1Turn ? "P1" : "P2"));
    }
}
