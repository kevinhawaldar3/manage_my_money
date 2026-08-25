import threading
import webbrowser
from flask import Flask, request, jsonify, render_template

import plaid_service
from shared_state import link_result_queue

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("plaid_link.html")

@app.route("/api/create_link_token")
def create_link_token():
    link_token = plaid_service.create_link_token()
    return jsonify({"link_token": link_token})

@app.route("/api/exchange_token", methods=["POST"])
def exchange_token_route():
    public_token = request.json["public_token"]
    plaid_service.exchange_public_token(public_token)
    link_result_queue.put("connected")
    return jsonify({"status": "success"})

def start_link_flow(port=5757):
    def run():
        app.run(port=port, debug=False, use_reloader=False)
    server_thread = threading.Thread(target=run, daemon=True)
    server_thread.start()
    webbrowser.open(f"http://127.0.0.1:{port}")