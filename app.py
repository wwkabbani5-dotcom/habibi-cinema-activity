"""
Habibi Cinema — Discord Activity Backend (Flask)
Handles Discord OAuth2 token exchange, serves the Activity page,
and proxies qfilm.tv to bypass iframe restrictions.
"""

import os
from flask import Flask, request, jsonify, send_from_directory, Response
import requests as http_requests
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
app = Flask(__name__, static_folder="static", static_url_path="")

CLIENT_ID = os.environ.get("DISCORD_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("DISCORD_CLIENT_SECRET", "")
MOVIE_URL = os.environ.get("MOVIE_WEBSITE_URL", "https://qfilm.tv")


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/token", methods=["POST"])
def exchange_token():
    """Exchange Discord OAuth2 code for access token."""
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
    """Return the proxy URL so the iframe loads through our server."""
    return jsonify({"url": "/proxy/"})


@app.route("/proxy/")
@app.route("/proxy/<path:path>")
def proxy(path=""):
    """Reverse proxy for the movie website — bypasses iframe restrictions."""
    target_url = f"{MOVIE_URL}/{path}"
    if request.query_string:
        target_url += f"?{request.query_string.decode()}"

    try:
        resp = http_requests.get(
            target_url,
            headers={
                "User-Agent": request.headers.get("User-Agent", ""),
                "Accept": request.headers.get("Accept", "*/*"),
                "Accept-Language": request.headers.get("Accept-Language", ""),
                "Referer": MOVIE_URL,
            },
            timeout=15,
        )
    except Exception as e:
        return f"Proxy error: {e}", 502

    excluded = {
        "x-frame-options",
        "content-security-policy",
        "content-encoding",
        "transfer-encoding",
        "connection",
    }
    headers = {
        k: v for k, v in resp.raw.headers.items()
        if k.lower() not in excluded
    }

    content = resp.content
    content_type = resp.headers.get("Content-Type", "")

    if "text/html" in content_type:
        text = content.decode("utf-8", errors="replace")
        text = text.replace(MOVIE_URL, "/proxy")
        text = text.replace("https://qfilm.tv", "/proxy")
        text = text.replace("http://qfilm.tv", "/proxy")
        text = text.replace("//qfilm.tv", "/proxy")
        content = text.encode("utf-8")
        headers["Content-Length"] = str(len(content))

    return Response(
        content,
        status=resp.status_code,
        headers=headers,
        content_type=content_type,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
