package org.example.server;

import java.io.IOException;
import java.net.ServerSocket;
import java.net.DatagramSocket;
import java.net.DatagramPacket;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class BattleshipServer {

    // TCP port for actual gameplay communication
    private static final int TCP_PORT = 6000;

    // UDP port used for server discovery (clients broadcast/search)
    private static final int UDP_PORT = 6001;

    // Thread pool for handling multiple clients simultaneously
    private final ExecutorService pool = Executors.newCachedThreadPool();

    public void start() throws Exception {
        System.out.println("=== Battleship Server Started ===");

        // Start the UDP discovery listener in a separate thread
        new Thread(this::startUDPDiscovery).start();

        // Create a TCP server socket for accepting client connections
        ServerSocket tcpServer = new ServerSocket(TCP_PORT);
        System.out.println("TCP listening on " + TCP_PORT);

        // Main loop: wait for clients and delegate each to a worker thread
        while (true) {
            var socket = tcpServer.accept();   // Wait for client connection
            pool.submit(new ClientHandler(socket));  // Handle client in thread
        }
    }

    /**
     * Handles UDP discovery so clients can locate the server automatically.
     * When a client sends "DISCOVER_SERVER", the server responds with "SERVER_HERE".
     */
    private void startUDPDiscovery() {
        try (DatagramSocket udp = new DatagramSocket(UDP_PORT)) {
            System.out.println("UDP discovery on " + UDP_PORT);

            byte[] buf = new byte[128];

            while (true) {
                // Receive a discovery packet
                DatagramPacket packet = new DatagramPacket(buf, buf.length);
                udp.receive(packet);

                String msg = new String(packet.getData(), 0, packet.getLength());

                // If client is asking for the server, respond
                if (msg.equals("DISCOVER_SERVER")) {
                    byte[] reply = "SERVER_HERE".getBytes();
                    DatagramPacket resp = new DatagramPacket(
                            reply,
                            reply.length,
                            packet.getAddress(),
                            packet.getPort()
                    );
                    udp.send(resp);  // Send reply to client
                }
            }
        } catch (IOException e) {
            // Convert checked exception to runtime for simplicity
            throw new RuntimeException(e);
        }
    }
}
