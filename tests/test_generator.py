# tests/test_generator.py
from job_generator.generator import generate_slurm_script

def test_generate_contains_sbatch():
    txt = generate_slurm_script('t', 2, 1, 'echo hi')
    assert '#SBATCH' in txt
    assert 'echo hi' in txt