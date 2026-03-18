from flask import Flask, jsonify, request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time
import random

app = Flask(__name__)

# Compteur total de requêtes HTTP
REQUEST_COUNT = Counter(
    "app_requests_total",
    "Nombre total de requêtes HTTP",
    ["method", "endpoint", "http_status"]
)

# Histogramme pour mesurer la durée des requêtes
REQUEST_LATENCY = Histogram(
    "app_request_latency_seconds",
    "Temps de réponse des requêtes HTTP",
    ["method", "endpoint"]
)

# Compteur d'erreurs applicatives
ERROR_COUNT = Counter(
    "app_errors_total",
    "Nombre total d'erreurs applicatives",
    ["endpoint"]
)

# Exemple d'une métrique métier
HOME_VISIT_COUNT = Counter(
    "app_home_visits_total",
    "Nombre de visites sur la page d'accueil"
)


@app.before_request
def start_timer():
    request.start_time = time.time()


@app.after_request
def record_metrics(response):
    latency = time.time() - getattr(request, "start_time", time.time())

    endpoint = request.path
    method = request.method
    status_code = response.status_code

    REQUEST_COUNT.labels(
        method=method,
        endpoint=endpoint,
        http_status=status_code
    ).inc()

    REQUEST_LATENCY.labels(
        method=method,
        endpoint=endpoint
    ).observe(latency)

    if status_code >= 500:
        ERROR_COUNT.labels(endpoint=endpoint).inc()

    return response


@app.route("/")
def home():
    HOME_VISIT_COUNT.inc()
    return jsonify({
        "message": "Bienvenue sur l'application de monitoring DevOps",
        "status": "ok"
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy"
    })


@app.route("/slow")
def slow():
    delay = random.uniform(0.5, 2.0)
    time.sleep(delay)
    return jsonify({
        "message": "Réponse lente simulée",
        "delay_seconds": round(delay, 2)
    })


@app.route("/error")
def error():
    return jsonify({
        "message": "Erreur simulée"
    }), 500


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
