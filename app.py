"""
Habibi Cinema — Discord Activity Backend (Flask)
"""
import os
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder="static", static_url_path="")

CLIENT_ID = os.environ.get("DISCORD_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("DISCORD_CLIENT_SECRET", "")
WORKER_URL = os.environ.get(
    "WORKER_PROXY_URL",
    "https://habibi-cinema-proxy.wwkabbani5.workers.dev"
)
REDIRECT_URI = f"https://{CLIENT_ID}.discordsays.com"


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/token", methods=["POST"])
def exchange_token():
    import requests as http_requests
    data = request.json
    code = data.get("code", "")
    resp = http_requests.post(
        "https://discord.com/api/oauth2/token",
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token_data = resp.json()
    return jsonify({"access_token": token_data.get("access_token", "")})


@app.route("/api/movie-url")
def movie_url():
    return jsonify({"url": WORKER_URL})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
