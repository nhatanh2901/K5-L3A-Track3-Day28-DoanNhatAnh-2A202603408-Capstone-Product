"""Run the frozen CLI and archive its generated outputs without editing them."""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

if __name__ == '__main__':
    label = sys.argv[1]
    if not label.replace('_', '').isalnum():
        raise ValueError('Snapshot label must be alphanumeric or underscore')
    subprocess.run([sys.executable, 'run.py', 'all'], cwd=ROOT, check=True)
    target = ROOT / 'results' / 'history' / label
    target.mkdir(parents=True, exist_ok=False)
    for file in (ROOT / 'results').iterdir():
        if file.suffix in ('.json', '.jsonl') and file.name != 'score_public.json':
            shutil.copyfile(file, target / file.name)
