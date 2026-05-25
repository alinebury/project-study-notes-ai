from app.core.config import _normalize_database_url


def test_normalize_database_url_keeps_sqlite_unchanged():
    url = "sqlite:///./study_notes_local.db"

    assert _normalize_database_url(url) == url


def test_normalize_database_url_encodes_password_with_reserved_characters():
    raw_url = "postgresql+psycopg://postgres:p@ss:w@rd*@db.example.com:5432/postgres?sslmode=require"

    normalized = _normalize_database_url(raw_url)

    assert normalized == "postgresql+psycopg://postgres:p%40ss%3Aw%40rd%2A@db.example.com:5432/postgres?sslmode=require"


def test_normalize_database_url_keeps_already_encoded_credentials():
    url = "postgresql+psycopg://postgres:p%40ss%3Aw%40rd%2A@db.example.com:5432/postgres?sslmode=require"

    assert _normalize_database_url(url) == url
