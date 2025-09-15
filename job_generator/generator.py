# job_generator/generator.py - helper to generate scheduler scripts (mock/demo)
def generate_slurm_script(job_name, cpus, mem, command, output_file=None):
    out = f'''#!/bin/bash
#SBATCH --job-name={job_name}
#SBATCH --cpus-per-task={cpus}
#SBATCH --mem={mem}G
#SBATCH --output={job_name}.out

{command}
'''
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(out)
    return out