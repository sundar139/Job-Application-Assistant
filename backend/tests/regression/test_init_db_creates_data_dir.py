"""Regression guard: startup must create the SQLite data directory.

A fresh checkout running ``uvicorn app.main:app`` with the default
``sqlite:///./data/app.db`` previously crashed with
``sqlite3.OperationalError: unable to open database file`` because nothing
created the ``data/`` directory. The test suite masked it: the ``db_session``
fixture pre-creates the directory. This test exercises ``init_db`` directly
against a non-existent nested directory.
"""

from pathlib import Path

import pytest

from app.core.config import reset_settings_cache
from app.db.init_db import init_db
from app.db.session import reset_engine_cache


def test_init_db_creates_missing_data_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_dir = tmp_path / "nested" / "data"
    storage_dir = data_dir / "storage"
    db_path = data_dir / "app.db"
    assert not data_dir.exists()

    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path.as_posix()}")
    monkeypatch.setenv("STORAGE_DIR", str(storage_dir))
    reset_settings_cache()
    reset_engine_cache()
    try:
        init_db()  # must not raise even though data_dir did not exist
        assert data_dir.exists()
        assert storage_dir.exists()
        assert db_path.exists()
    finally:
        reset_engine_cache()
        reset_settings_cache()
