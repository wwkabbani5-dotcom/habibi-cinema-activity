"""
Habibi Cinema — Discord Activity Backend (Flask)
Handles Discord OAuth2 token exchange and serves the Activity page.
Movie content is proxied through a Cloudflare Worker.
"""

import os
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder="static", static_url_path="")

CLIENT_ID = os.environ.get("DISCORD_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("DISCORD_CLIENT_SECRET", "")

# Cloudflare Worker proxy URL (bypasses iframe restrictions)
WORKER_URL = os.environ.get(
    "WORKER_PROXY_URL",
    "https://habibi-cinema-proxy.wwkabbani5.workers.dev"
)


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/token", methods=["POST"])
def exchange_token():
    """Exchange Discord OAuth2 code for access token."""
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
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )

    token_data = resp.json()
    return jsonify({"access_token": token_data.get("access_token", "")})


@app.route("/api/movie-url")
def movie_url():
    """Return the Cloudflare Worker proxy URL for the movie iframe."""
    return jsonify({"url": WORKER_URL})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
