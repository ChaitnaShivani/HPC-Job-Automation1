# monitoring/db.py - sqlite DB helper
import sqlite3
import datetime
import os

SCHEMA = '''
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_name TEXT,
    cpus INTEGER,
    mem INTEGER,
    command TEXT,
    scheduler TEXT,
    status TEXT,
    created_at TEXT,
    started_at TEXT,
    finished_at TEXT,
    output_path TEXT
);
'''

def get_conn(db_path='jobs.db'):
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path='jobs.db'):
    os.makedirs(os.path.dirname(db_path) or '.', exist_ok=True)
    conn = get_conn(db_path)
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()

def list_jobs(db_path='jobs.db'):
    conn = get_conn(db_path)
    rows = conn.execute('SELECT * FROM jobs ORDER BY id DESC').fetchall()
    conn.close()
    return rows

def add_job(db_path, job_name, cpus, mem, command, scheduler):
    conn = get_conn(db_path)
    now = datetime.datetime.utcnow().isoformat()
    cur = conn.execute(
        'INSERT INTO jobs (job_name, cpus, mem, command, scheduler, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
        (job_name, cpus, mem, command, scheduler, 'QUEUED', now)
    )
    conn.commit()
    jid = cur.lastrowid
    conn.close()
    return jid

def update_job_status(db_path, job_id, status, started_at=None, finished_at=None, output_path=None):
    conn = get_conn(db_path)
    cur = conn.cursor()
    if started_at:
        cur.execute('UPDATE jobs SET status=?, started_at=? WHERE id=?', (status, started_at, job_id))
    elif finished_at is not None:
        cur.execute('UPDATE jobs SET status=?, finished_at=?, output_path=? WHERE id=?', (status, finished_at, output_path, job_id))
    else:
        cur.execute('UPDATE jobs SET status=? WHERE id=?', (status, job_id))
    conn.commit()
    conn.close()

def get_job(db_path, job_id):
    conn = get_conn(db_path)
    row = conn.execute('SELECT * FROM jobs WHERE id=?', (job_id,)).fetchone()
    conn.close()
    return row