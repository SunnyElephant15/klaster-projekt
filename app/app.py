import os
from flask import Flask, jsonify, render_template
import redis
from redis.exceptions import RedisError

app = Flask(__name__)

APP_TITLE = os.getenv("APP_TITLE", "CloudCounter")
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
APP_VERSION = os.getenv("APP_VERSION", "1.0")
POD_NAME = os.getenv("HOSTNAME", os.uname().nodename)
REDIS_TIMEOUT = float(os.getenv("REDIS_TIMEOUT", "1.0"))

COUNTER_KEY = "page_views"


def get_redis_client() -> redis.Redis:
    return redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        socket_timeout=REDIS_TIMEOUT,
        socket_connect_timeout=REDIS_TIMEOUT,
        decode_responses=True,
    )


@app.get("/")
def index():
    client = get_redis_client()
    try:
        visits = int(client.incr(COUNTER_KEY))
        db_status = "ok"
    except RedisError:
        visits = None
        db_status = "unavailable"

    return render_template(
        "index.html",
        title=APP_TITLE,
        visits=visits,
        pod=POD_NAME,
        version=APP_VERSION,
        db_status=db_status,
    )


@app.get("/api/stats")
def api_stats():
    client = get_redis_client()
    try:
        raw = client.get(COUNTER_KEY)
        visits = int(raw) if raw is not None else 0
        return jsonify({"visits": visits, "pod": POD_NAME, "version": APP_VERSION}), 200
    except RedisError as exc:
        return jsonify({"error": "redis_unavailable", "detail": str(exc)}), 503


@app.get("/healthz")
def healthz():
    return jsonify({"status": "ok", "pod": POD_NAME, "version": APP_VERSION}), 200


@app.get("/readyz")
def readyz():
    client = get_redis_client()
    try:
        pong = client.ping()
        if not pong:
            return jsonify({"status": "not_ready", "redis": "no_pong"}), 503
        return jsonify({"status": "ready", "redis": "ok"}), 200
    except RedisError as exc:
        return jsonify({"status": "not_ready", "redis": str(exc)}), 503