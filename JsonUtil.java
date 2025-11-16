package org.example.server;

import com.google.gson.*;

public class JsonUtil {

    // Shared Gson instance used to serialize and deserialize JSON
    private static final Gson gson = new Gson();

    /**
     * Parses a JSON-formatted string into a JsonObject.
     *
     * @param json raw JSON text received from a client
     * @return JsonObject representation of the message
     */
    public static JsonObject parse(String json) {
        return gson.fromJson(json, JsonObject.class);
    }

    /**
     * Creates a JSON message indicating a successful operation.
     * Example:
     * {
     *   "type": "ok",
     *   "msg": "placements_ok"
     * }
     *
     * @param msg status message
     * @return JSON string
     */
    public static String success(String msg) {
        JsonObject o = new JsonObject();
        o.addProperty("type", "ok");
        o.addProperty("msg", msg);
        return gson.toJson(o);
    }

    /**
     * Creates an informational JSON message.
     * Used for states like "waiting_opponent" or "already_in_game".
     *
     * Example:
     * {
     *   "type": "info",
     *   "msg": "waiting_opponent"
     * }
     *
     * @param msg informational text
     * @return JSON string
     */
    public static String info(String msg) {
        JsonObject o = new JsonObject();
        o.addProperty("type", "info");
        o.addProperty("msg", msg);
        return gson.toJson(o);
    }

    /**
     * Creates a JSON message representing the result of a shot fired by a player.
     *
     * Example:
     * {
     *   "type": "shot_result",
     *   "x": 4,
     *   "y": 7,
     *   "result": "hit",
     *   "self": false
     * }
     *
     * @param x     target X coordinate
     * @param y     target Y coordinate
     * @param res   result ("hit", "miss", "sunk")
     * @param self  true if this result is for the player who fired the shot,
     *              false if it should be sent to the opponent
     * @return JSON string
     */
    public static String shotResult(int x, int y, String res, boolean self) {
        JsonObject o = new JsonObject();
        o.addProperty("type", "shot_result");
        o.addProperty("x", x);
        o.addProperty("y", y);
        o.addProperty("result", res);
        o.addProperty("self", self);
        return gson.toJson(o);
    }
}
