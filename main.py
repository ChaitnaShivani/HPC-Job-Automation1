import argparse
import os
from submission_engine.engine import submit_job
from monitoring.db import init_db, list_jobs
from monitoring.worker import run_worker
from ui.dashboard import create_app

DB_PATH = os.path.join(os.path.dirname(__file__), 'jobs.db')

def main():
    parser = argparse.ArgumentParser(description='HPC Job Automation (mock)')
    subparsers = parser.add_subparsers(dest='cmd')

    subparsers.add_parser('init-db', help='Initialize jobs database')

    p_submit = subparsers.add_parser('submit', help='Submit a job')
    p_submit.add_argument('--job-name', required=True)
    p_submit.add_argument('--cpus', type=int, default=1)
    p_submit.add_argument('--mem', type=int, default=1)
    p_submit.add_argument('--command', required=True)
    p_submit.add_argument('--scheduler', choices=['mock','local'], default='mock')

    subparsers.add_parser('worker', help='Run the mock scheduler worker')

    p_dashboard = subparsers.add_parser('dashboard', help='Start the Flask dashboard')
    p_dashboard.add_argument('--host', default='127.0.0.1')
    p_dashboard.add_argument('--port', type=int, default=5000)

    subparsers.add_parser('list', help='List jobs')

    args = parser.parse_args()

    if args.cmd == 'init-db':
        init_db(DB_PATH)
        print('DB initialized:', DB_PATH)
    elif args.cmd == 'submit':
        init_db(DB_PATH)
        jid = submit_job(DB_PATH, job_name=args.job_name, cpus=args.cpus, mem=args.mem,
                         command=args.command, scheduler=args.scheduler)
        print('Submitted job id:', jid)
    elif args.cmd == 'worker':
        init_db(DB_PATH)
        print('Starting worker (Ctrl+C to stop)...')
        run_worker(DB_PATH, poll_interval=2)
    elif args.cmd == 'dashboard':
        init_db(DB_PATH)
        app = create_app(DB_PATH)
        app.run(host=args.host, port=args.port, debug=False)
    elif args.cmd == 'list':
        init_db(DB_PATH)
        rows = list_jobs(DB_PATH)
        for r in rows:
            print(dict(r))
    else:
        parser.print_help()

if __name__ == '__main__':
    main()