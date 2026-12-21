"""Single-worker store. Only keyed caller digests, game tickets and expiry times."""
import sqlite3
import time

class Checkpoints:
    def __init__(self,path,limit=4096):
        self.db=sqlite3.connect(path,timeout=.1,check_same_thread=False)
        self.limit=limit
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=NORMAL;
        PRAGMA secure_delete=ON;
        CREATE TABLE IF NOT EXISTS saves(
            caller BLOB PRIMARY KEY NOT NULL, ticket TEXT NOT NULL, expires REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS ttl ON saves(expires);
        """)
        self.purge(time.time())
    def purge(self,now):
        with self.db:
            self.db.execute('DELETE FROM saves WHERE expires<=?',(now,))
    def put(self,key,ticket,ttl):
        now=time.time()
        with self.db:
            self.db.execute('DELETE FROM saves WHERE expires<=?',(now,))
            self.db.execute('INSERT OR REPLACE INTO saves VALUES(?,?,?)',(key,ticket,now+ttl))
            self.db.execute('DELETE FROM saves WHERE rowid IN (SELECT rowid FROM saves ORDER BY expires DESC,rowid DESC LIMIT -1 OFFSET ?)',(self.limit,))
    def get(self,key,now):
        self.purge(now)
        row=self.db.execute('SELECT ticket FROM saves WHERE caller=?',(key,)).fetchone()
        return row[0] if row else None
    def forget(self,key):
        with self.db:self.db.execute('DELETE FROM saves WHERE caller=?',(key,))
    def clear(self):
        with self.db:self.db.execute('DELETE FROM saves')
