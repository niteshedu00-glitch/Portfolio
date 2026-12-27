from app.core.config import build_database_url


def test_database_url_preserves_passwords_with_url_reserved_characters(monkeypatch):
    monkeypatch.setenv("DB_HOST", "db")
    monkeypatch.setenv("DB_USER", "portfolio")
    monkeypatch.setenv("DB_PASSWORD", "test@password:with/slashes")
    monkeypatch.setenv("DB_NAME", "portfolio")
    monkeypatch.setenv("DB_PORT", "5432")

    url = build_database_url()

    assert url.host == "db"
    assert url.password == "test@password:with/slashes"
