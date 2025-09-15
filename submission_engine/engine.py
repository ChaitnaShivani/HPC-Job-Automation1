# submission_engine/engine.py - mock + local submission engine
import subprocess, os, datetime
from monitoring.db import add_job, update_job_status

def submit_job(db_path, job_name, cpus, mem, command, scheduler='mock'):
    if scheduler == 'mock':
        jid = add_job(db_path, job_name, cpus, mem, command, scheduler)
        return jid
    elif scheduler == 'local':
        jid = add_job(db_path, job_name, cpus, mem, command, scheduler)
        started_at = datetime.datetime.utcnow().isoformat()
        update_job_status(db_path, jid, 'RUNNING', started_at=started_at)
        out_dir = os.path.join(os.path.dirname(db_path) or '.', 'jobs')
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, f'{jid}.out')
        with open(out_path, 'w', encoding='utf-8') as f:
            proc = subprocess.run(command, shell=True, stdout=f, stderr=subprocess.STDOUT)
            code = proc.returncode
        finished_at = datetime.datetime.utcnow().isoformat()
        status = 'COMPLETED' if code == 0 else 'FAILED'
        update_job_status(db_path, jid, status, finished_at=finished_at, output_path=out_path)
        return jid
    else:
        raise ValueError('Unknown scheduler')