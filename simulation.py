# simulation.py - sample job that prints steps
import time
print('Simulation started')
for i in range(1,6):
    print('step', i)
    time.sleep(1)
print('Simulation finished')