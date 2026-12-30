import os

from flask import Flask

app = Flask(__name__)


# page principale : renvoie la version et le pod qui répond
@app.route("/")
def accueil():
    return {
        "message": "Bonjour depuis Kubernetes",
        "version": os.environ.get("APP_VERSION", "dev"),
        "pod": os.environ.get("HOSTNAME", "inconnu"),
    }


# utilisé par kubernetes pour savoir si le pod va bien
@app.route("/health")
def health():
    return {"status": "ok"}
