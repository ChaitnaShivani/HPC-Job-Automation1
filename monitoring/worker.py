# monitoring/worker.py - mock worker that runs QUEUED jobs locally
import time, subprocess, os, datetime
from monitoring.db import get_conn

def run_worker(db_path='jobs.db', poll_interval=3):
    os.makedirs(os.path.join(os.path.dirname(db_path) or '.', 'jobs'), exist_ok=True)
    conn = get_conn(db_path)
    try:
        while True:
            rows = conn.execute("SELECT id, command FROM jobs WHERE status='QUEUED' ORDER BY id ASC").fetchall()
            if not rows:
                time.sleep(poll_interval)
                continue
            for row in rows:
                jid = row['id']
                cmd = row['command']
                started_at = datetime.datetime.utcnow().isoformat()
                conn.execute('UPDATE jobs SET status=?, started_at=? WHERE id=?', ('RUNNING', started_at, jid))
                conn.commit()

                out_path = os.path.join(os.path.dirname(db_path) or '.', 'jobs', f'{jid}.out')
                with open(out_path, 'w', encoding='utf-8') as f:
                    proc = subprocess.run(cmd, shell=True, stdout=f, stderr=subprocess.STDOUT)
                    code = proc.returncode

                finished_at = datetime.datetime.utcnow().isoformat()
                status = 'COMPLETED' if code == 0 else 'FAILED'
                conn.execute('UPDATE jobs SET status=?, finished_at=?, output_path=? WHERE id=?', (status, finished_at, out_path, jid))
                conn.commit()
            time.sleep(poll_interval)
    except KeyboardInterrupt:
        print('Worker stopped.')
    finally:
        conn.close()