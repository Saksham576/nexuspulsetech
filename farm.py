"""runs this machine's share of every job in jobs.txt"""
import subprocess,sys,os
for l in open('jobs.txt'):
    l=l.split('#')[0].split()
    if l:
        env=dict(os.environ); 
        while '=' in l[0]: k,v=l.pop(0).split('='); env[k]=v
        print('>>',l,flush=True); subprocess.run([sys.executable,*l],env=env)
