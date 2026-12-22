"""Local, versioned preferences shared by independent assistant sessions."""
import sqlite3
from contextlib import closing
from pathlib import Path


class Conflict(Exception):
    """A different editor changed this preference first."""


class Desk:
    def __init__(self, path):
        self.path = Path(path)
        self.cache = {}
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS revisions(
              owner TEXT, field TEXT, version INTEGER, value TEXT,
              saved TEXT DEFAULT CURRENT_TIMESTAMP,
              PRIMARY KEY(owner, field, version));
            CREATE TABLE IF NOT EXISTS answers(
              id INTEGER PRIMARY KEY, owner TEXT, session TEXT, field TEXT,
              version INTEGER, answered TEXT DEFAULT CURRENT_TIMESTAMP);
            """)

    def correct(self, owner, field, value, expected):
        if not owner.strip() or not field.strip() or (value is not None and not value.strip()):
            raise ValueError("Use non-empty names and values or None to retire a fact")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            current = self._version(db, owner, field)
            if expected != current:
                raise Conflict(f"Refresh first: current version is {current}")
            db.execute("INSERT INTO revisions(owner,field,version,value) VALUES(?,?,?,?)",
                       (owner, field, current + 1, value))
        self.cache.pop((owner, field), None)
        return current + 1

    @staticmethod
    def _version(db, owner, field):
        return db.execute("SELECT COALESCE(MAX(version),0) FROM revisions WHERE owner=? AND field=?",
                          (owner, field)).fetchone()[0]

    def answer(self, owner, session, field):
        key = owner, field
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            version = self._version(db, *key)
            if key not in self.cache or self.cache[key][0] != version:
                row = db.execute("SELECT value FROM revisions WHERE owner=? AND field=? AND version=?",
                                 (*key, version)).fetchone()
                self.cache[key] = (version, row[0] if row else None)
            db.execute("INSERT INTO answers(owner,session,field,version) VALUES(?,?,?,?)",
                       (owner, session, field, version))
            value = self.cache[key][1]
            return f"{field}: {value}" if value is not None else "Please confirm " + field

    def history(self, owner):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("""SELECT r.field,r.version,r.value,a.id,a.session
              FROM revisions r LEFT JOIN answers a USING(owner,field,version)
              WHERE r.owner=? ORDER BY r.field,r.version,a.id""", (owner,)).fetchall()
