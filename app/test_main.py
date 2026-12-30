from main import app


def test_health():
    reponse = app.test_client().get("/health")
    assert reponse.status_code == 200
    assert reponse.get_json() == {"status": "ok"}


def test_accueil_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "v9")
    reponse = app.test_client().get("/")
    assert reponse.get_json()["version"] == "v9"
