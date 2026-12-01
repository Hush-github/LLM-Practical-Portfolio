import json
import re
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from . import config


@contextmanager
def connection():
    db = sqlite3.connect(config.DB, timeout=15)
    db.row_factory = sqlite3.Row
    try:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS facts(session TEXT, key TEXT, value TEXT,
            PRIMARY KEY(session,key));
        CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, session TEXT,
            role TEXT, content TEXT);
        CREATE TABLE IF NOT EXISTS approvals(code TEXT PRIMARY KEY, session TEXT,
            action TEXT, payload TEXT, status TEXT, created TEXT);
        ''')
        yield db
        db.commit()
    finally:
        db.close()


def remember(session, text):
    matches = [(key, re.search(pattern, text, re.I)) for key, pattern in [
        ('name', r"^(?:my name is|i am called)\s+([^.!?\n]+)"),
        ('degree', r'^my (?:degree|programme|program) is\s+([^.!?\n]+)'),
        ('preference', r'^i (?:prefer|like)\s+([^.!?\n]+)')]]
    with connection() as db:
        for key, match in matches:
            if match:
                db.execute('INSERT OR REPLACE INTO facts VALUES(?,?,?)',
                           (session, key, match[1].strip()))


def facts(session, query):
    with connection() as db:
        rows = db.execute('SELECT key,value FROM facts WHERE session=? ORDER BY key', (session,)).fetchall()
    words = set(re.findall(r'\w+', query.lower()))
    filtered = [r for r in rows if r['key'] in words or words.intersection(re.findall(r'\w+', r['value'].lower()))]
    return '\n'.join(f'{r["key"]}: {r["value"]}' for r in filtered or rows) or 'No stored information.'


def history(session):
    with connection() as db:
        rows = db.execute('SELECT role,content FROM messages WHERE session=? ORDER BY id DESC LIMIT 12', (session,)).fetchall()
    return [(r['role'], r['content']) for r in reversed(rows)]


def save_turn(session, question, answer):
    with connection() as db:
        db.executemany('INSERT INTO messages(session,role,content) VALUES(?,?,?)',
                       [(session, 'user', question), (session, 'assistant', answer)])


def propose(session, action, payload):
    code = secrets.token_hex(4).upper()
    with connection() as db:
        db.execute('INSERT INTO approvals VALUES(?,?,?,?,?,?)',
                   (code, session, action, json.dumps(payload, ensure_ascii=False), 'pending', datetime.now(timezone.utc).isoformat()))
    return f'Proposed {action}: {json.dumps(payload, ensure_ascii=False)}\nTo approve, type APPROVE {code}; to cancel, type CANCEL {code}.'


def claim(session, code, cancel=False):
    with connection() as db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT * FROM approvals WHERE session=? AND code=? AND status="pending"', (session, code)).fetchone()
        if not row:
            raise ValueError('No pending action with that code in this session.')
        if (datetime.now(timezone.utc) - datetime.fromisoformat(row['created'])).total_seconds() > 900:
            raise ValueError('Approval expired. Request a new proposal.')
        db.execute('UPDATE approvals SET status=? WHERE code=?', ('cancelled' if cancel else 'executing', code))
        return row['action'], json.loads(row['payload'])


def finish(code, status):
    with connection() as db:
        db.execute('UPDATE approvals SET status=? WHERE code=? AND status="executing"', (status, code))
