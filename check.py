import os,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
for cmd in [['-m','unittest','discover','-s','tests'],['examples/replay.py'],['scripts/analyze.py','references/example.txt','--notes','references/notes.json','--share']]:
    subprocess.run([sys.executable,'-B',*cmd],cwd=root,check=True)
