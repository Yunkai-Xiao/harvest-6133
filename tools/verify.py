"""Check the published inventory, shot sequence and hashes. Python 3.12, standard library."""
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def digest(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()

def check_frames(base):
    cursor = 1
    wanted = set()
    with (ROOT/'shotlist.csv').open(encoding='utf8') as fp:
        for ix, shot in enumerate(csv.DictReader(fp),1):
            if shot['id'] != f'S{ix:02}' or int(shot['first_frame']) != cursor:
                raise ValueError('Shot gap at frame '+str(cursor))
            for f in range(cursor, int(shot['last_frame'])+1):
                rel = f"S{ix:02}/B_{f:04}.png"
                p = base/rel
                if not p.is_file():
                    raise ValueError(f"Missing frame {f} at {rel}")
                with p.open('rb') as image:
                    header = image.read(26)
                if header != bytes.fromhex('89504e470d0a1a0a0000000d4948445200000500000002d01002'):
                    raise ValueError('Expected 1280 x 720 RGB16 at '+rel)
                wanted.add(rel)
                cursor += 1
    if cursor != 433 or ix != 7 or {p.relative_to(base).as_posix() for p in base.rglob('*.png')} != wanted:
        raise ValueError('Frame folder mismatch')
    print('7 shots, 432 consecutive RGB16 PNG frames')

def verify():
    check_frames(ROOT/'04_render')
    manifest = json.loads((ROOT/'manifest.json').read_text('utf8'))
    inventory = ROOT/'rights/files.csv'
    if digest(inventory) != manifest['file_table_sha256']:
        raise ValueError('Bad file inventory')
    with inventory.open(encoding='utf8') as fp:
        entries = list(csv.DictReader(fp))
    if len(entries) != manifest['indexed_files']:
        raise ValueError('File count mismatch')
    for e in entries:
        p = ROOT/e['path']
        if not p.resolve().is_relative_to(ROOT) or p.stat().st_size != int(e['bytes']) or digest(p)!=e['sha256']:
            raise ValueError(e['path'])
    print('File hashes OK:',len(entries))
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--frames':
        check_frames(Path(sys.argv[2]))
    elif len(sys.argv)==1:
        verify()
    else:
        raise SystemExit('Usage: verify.py [--frames 04_render]')


