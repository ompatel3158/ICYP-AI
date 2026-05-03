from flask import Flask, request, jsonify, render_template
import os
import uuid
import threading
import time

import config
from agent import (
    Memory,
    run_agent_loop,
)
from audio import listen_stt
from vision_control import capture_screen_base64

app = Flask(__name__)

AUTO_LOOP_LOCK = threading.Lock()
AUTO_LOOP_STATE = {
    "running": False,
    "thread": None,
    "session_id": "",
    "goal": "",
    "interval_seconds": config.AUTO_LOOP_DEFAULT_INTERVAL_SECONDS,
    "iterations": 0,
    "last_message": "",
    "last_actions": [],
    "last_reasoning": "",
    "last_error": "",
    "updated_at": 0,
    "stall_count": 0,
    "last_fingerprint": "",
}


def _autonomous_loop_worker(session_id: str, goal: str, interval_seconds: int):
    memory = Memory(session_id)
    max_stalls = 4

    while True:
        with AUTO_LOOP_LOCK:
            if not AUTO_LOOP_STATE["running"]:
                break

        try:
            message, actions, reasoning = run_agent_loop(goal, memory, autonomous=True)
            fingerprint = f"{message}|{'|'.join(actions)}|{reasoning}"

            with AUTO_LOOP_LOCK:
                if fingerprint == AUTO_LOOP_STATE["last_fingerprint"]:
                    AUTO_LOOP_STATE["stall_count"] += 1
                else:
                    AUTO_LOOP_STATE["stall_count"] = 0
                AUTO_LOOP_STATE["last_fingerprint"] = fingerprint

                AUTO_LOOP_STATE["iterations"] += 1
                AUTO_LOOP_STATE["last_message"] = message
                AUTO_LOOP_STATE["last_actions"] = actions
                AUTO_LOOP_STATE["last_reasoning"] = reasoning
                AUTO_LOOP_STATE["last_error"] = ""
                AUTO_LOOP_STATE["updated_at"] = int(time.time())

                if AUTO_LOOP_STATE["stall_count"] >= max_stalls:
                    AUTO_LOOP_STATE["running"] = False
                    AUTO_LOOP_STATE["last_message"] = "Autonomous task stopped after repeated stalls."
        except Exception as e:
            with AUTO_LOOP_LOCK:
                AUTO_LOOP_STATE["last_error"] = str(e)
                AUTO_LOOP_STATE["updated_at"] = int(time.time())
                AUTO_LOOP_STATE["stall_count"] += 1
                if AUTO_LOOP_STATE["stall_count"] >= max_stalls:
                    AUTO_LOOP_STATE["running"] = False

        sleep_steps = max(1, int(interval_seconds * 10))
        for _ in range(sleep_steps):
            with AUTO_LOOP_LOCK:
                if not AUTO_LOOP_STATE["running"]:
                    break
            time.sleep(0.1)

    with AUTO_LOOP_LOCK:
        AUTO_LOOP_STATE["running"] = False
        AUTO_LOOP_STATE["thread"] = None
        AUTO_LOOP_STATE["updated_at"] = int(time.time())
        AUTO_LOOP_STATE["stall_count"] = 0
        AUTO_LOOP_STATE["last_fingerprint"] = ""

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/sessions", methods=["GET"])
def get_sessions():
    sessions = []
    if os.path.exists(config.SESSIONS_DIR):
        for file in os.listdir(config.SESSIONS_DIR):
            if file.endswith(".json"):
                sessions.append(file.replace(".json", ""))
    sessions.sort(reverse=True)
    return jsonify({"sessions": sessions})

@app.route("/api/sessions", methods=["POST"])
def create_session():
    new_id = str(uuid.uuid4())[:8]
    memory = Memory(new_id)
    memory._save_memory() # Persist the new file immediately
    return jsonify({"session_id": new_id})

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    prompt = data.get("prompt", "")
    session_id = data.get("session_id", "default")
    
    if not prompt:
        return jsonify({"error": "No prompt provided"}), 400

    with AUTO_LOOP_LOCK:
        if AUTO_LOOP_STATE["running"]:
            return jsonify({"error": "Autonomous mode is running. Stop auto mode before manual control."}), 409
        
    memory = Memory(session_id)
    
    try:
        agent_text, actions_taken, reasoning = run_agent_loop(prompt, memory)
        return jsonify({
            "response": agent_text,
            "actions": actions_taken,
            "reasoning": reasoning,
            "history": memory.history
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route("/api/chat/history", methods=["GET"])
def get_chat_history():
    session_id = request.args.get("session_id", "default")
    memory = Memory(session_id)
    return jsonify({"history": memory.history})


@app.route("/api/watch", methods=["GET"])
def watch_state():
    session_id = request.args.get("session_id", "default")
    include_image = (request.args.get("include_image", "1") or "1") != "0"

    memory = Memory(session_id)
    latest = memory.history[-1] if memory.history else None

    with AUTO_LOOP_LOCK:
        auto_snapshot = {
            "running": AUTO_LOOP_STATE["running"],
            "session_id": AUTO_LOOP_STATE["session_id"],
            "goal": AUTO_LOOP_STATE["goal"],
            "interval_seconds": AUTO_LOOP_STATE["interval_seconds"],
            "iterations": AUTO_LOOP_STATE["iterations"],
            "last_message": AUTO_LOOP_STATE["last_message"],
            "last_actions": AUTO_LOOP_STATE["last_actions"],
            "last_reasoning": AUTO_LOOP_STATE["last_reasoning"],
            "last_error": AUTO_LOOP_STATE["last_error"],
            "updated_at": AUTO_LOOP_STATE["updated_at"],
        }

    payload = {
        "session_id": session_id,
        "latest_interaction": latest,
        "auto": auto_snapshot,
        "server_time": int(time.time()),
    }

    if include_image:
        try:
            b64 = capture_screen_base64()
            payload["image"] = f"data:image/jpeg;base64,{b64}"
        except Exception as e:
            payload["image_error"] = str(e)

    return jsonify(payload)

@app.route("/api/screenshot", methods=["GET"])
def get_screenshot():
    try:
        b64 = capture_screen_base64()
        return jsonify({"image": f"data:image/jpeg;base64,{b64}"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/listen", methods=["GET"])
def listen_microphone():
    """Trigger local STT and return the transcribed text to the UI to send as a prompt"""
    try:
        text = listen_stt()
        return jsonify({"text": text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/auto/start", methods=["POST"])
def auto_start():
    data = request.json or {}
    session_id = data.get("session_id", "default")
    goal = (data.get("goal") or "").strip()
    interval_seconds = int(data.get("interval_seconds", config.AUTO_LOOP_DEFAULT_INTERVAL_SECONDS))

    if not goal:
        return jsonify({"error": "Autonomous goal is required."}), 400

    interval_seconds = max(config.AUTO_LOOP_MIN_INTERVAL_SECONDS, min(config.AUTO_LOOP_MAX_INTERVAL_SECONDS, interval_seconds))

    with AUTO_LOOP_LOCK:
        if AUTO_LOOP_STATE["running"]:
            return jsonify({"error": "Autonomous mode is already running."}), 409

        AUTO_LOOP_STATE["running"] = True
        AUTO_LOOP_STATE["session_id"] = session_id
        AUTO_LOOP_STATE["goal"] = goal
        AUTO_LOOP_STATE["interval_seconds"] = interval_seconds
        AUTO_LOOP_STATE["iterations"] = 0
        AUTO_LOOP_STATE["last_message"] = ""
        AUTO_LOOP_STATE["last_actions"] = []
        AUTO_LOOP_STATE["last_reasoning"] = ""
        AUTO_LOOP_STATE["last_error"] = ""
        AUTO_LOOP_STATE["updated_at"] = int(time.time())
        AUTO_LOOP_STATE["stall_count"] = 0
        AUTO_LOOP_STATE["last_fingerprint"] = ""

        thread = threading.Thread(
            target=_autonomous_loop_worker,
            args=(session_id, goal, interval_seconds),
            daemon=True,
        )
        AUTO_LOOP_STATE["thread"] = thread
        thread.start()

    return jsonify({"status": "started", "session_id": session_id, "interval_seconds": interval_seconds})


@app.route("/api/auto/stop", methods=["POST"])
def auto_stop():
    with AUTO_LOOP_LOCK:
        AUTO_LOOP_STATE["running"] = False
        AUTO_LOOP_STATE["updated_at"] = int(time.time())
    return jsonify({"status": "stopping"})


@app.route("/api/auto/status", methods=["GET"])
def auto_status():
    with AUTO_LOOP_LOCK:
        return jsonify({
            "running": AUTO_LOOP_STATE["running"],
            "session_id": AUTO_LOOP_STATE["session_id"],
            "goal": AUTO_LOOP_STATE["goal"],
            "interval_seconds": AUTO_LOOP_STATE["interval_seconds"],
            "iterations": AUTO_LOOP_STATE["iterations"],
            "last_message": AUTO_LOOP_STATE["last_message"],
            "last_actions": AUTO_LOOP_STATE["last_actions"],
            "last_reasoning": AUTO_LOOP_STATE["last_reasoning"],
            "last_error": AUTO_LOOP_STATE["last_error"],
            "updated_at": AUTO_LOOP_STATE["updated_at"],
        })


@app.route("/api/kill-switch", methods=["POST"])
def kill_switch():
    with AUTO_LOOP_LOCK:
        AUTO_LOOP_STATE["running"] = False
        AUTO_LOOP_STATE["last_message"] = "Kill switch triggered by user."
        AUTO_LOOP_STATE["updated_at"] = int(time.time())
    return jsonify({"status": "killed"})

if __name__ == "__main__":
    # Securely bind only to localhost to prevent network intruders from controlling the PC
    print("Starting Local UI Dashboard at http://127.0.0.1:5050")
    app.run(host="127.0.0.1", port=5050, debug=False, use_reloader=False)
