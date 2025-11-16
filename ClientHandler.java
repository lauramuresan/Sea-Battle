package org.example.server;

import java.io.*;
import java.net.Socket;

public class ClientHandler implements Runnable {

    // The TCP socket connected to this client
    private final Socket socket;

    /**
     * Holds a player waiting for an opponent.
     * When two players send valid ship placements, they are matched into a game.
     */
    private static GameSession waitingPlayer = null;

    public ClientHandler(Socket socket) {
        this.socket = socket;
    }

    @Override
    public void run() {
        try (
                // Input reader for messages from the client
                BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream()));
                // Output writer for sending responses back to the client
                PrintWriter out = new PrintWriter(socket.getOutputStream(), true)
        ) {
            System.out.println("Client connected: " + socket.getInetAddress());

            // Each connected client gets its own temporary GameState (ships, hits, etc.)
            GameState state = new GameState();

            while (true) {

                // Read a full JSON message from the client
                String line = in.readLine();
                if (line == null)
                    break; // Client disconnected

                var msg = JsonUtil.parse(line);

                // Process message based on "type"
                switch (msg.get("type").getAsString()) {

                    case "ship_placement" -> {
                        var ships = msg.getAsJsonArray("ships");
                        System.out.println("Received ship placement with " + ships.size() + " ships from " + socket.getInetAddress());

                        // If this client is already in a game, ignore extra placements
                        if (GameSession.isInGame(this)) {
                            System.out.println("Client already in game, ignoring ship placement");
                            out.println(JsonUtil.info("already_in_game"));
                            break;
                        }

                        // Save the ship placement for this player
                        state.setShips(ships);
                        out.println(JsonUtil.success("placements_ok"));

                        synchronized (ClientHandler.class) {

                            // If no player is waiting, this client becomes Player 1
                            if (waitingPlayer == null) {
                                waitingPlayer = new GameSession(this, state, out);
                                out.println(JsonUtil.info("waiting_opponent"));
                                System.out.println("Player 1 waiting for opponent");
                            } else {

                                // If the waiting player is still valid, match them to start a game
                                if (waitingPlayer.isValid()) {
                                    GameSession game = waitingPlayer;
                                    waitingPlayer = null; // Reset waiting slot
                                    game.startGameWith(this, state, out);
                                    System.out.println("Player 2 connected - game starting!");

                                } else {
                                    // Waiting player not valid anymore → replace them with new waiting player
                                    waitingPlayer = new GameSession(this, state, out);
                                    out.println(JsonUtil.info("waiting_opponent"));
                                    System.out.println("Previous waiting player expired, new Player 1 waiting");
                                }
                            }
                        }
                    }

                    case "shot" -> {
                        // Delegates hit/miss logic to GameSession
                        GameSession.handleShot(this, msg);
                    }
                }
            }

        } catch (Exception e) {
            System.out.println("Client disconnected.");
        }
    }
}
