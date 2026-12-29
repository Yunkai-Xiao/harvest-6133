"""Compare the seven nominated master frames with a fresh render location."""
import av, csv, hashlib, sys
import numpy as np
from PIL import Image
from pathlib import Path

package = Path(__file__).resolve().parents[1]
proof = package / '08_preview/proof'
proof.mkdir(exist_ok=True)
repeat = Path(sys.argv[1])
rows = []

def read(path):
    with av.open(str(path)) as source:
        frame = next(source.decode(video=0))
        assert (frame.width, frame.height, frame.format.name) == (1280, 720, 'rgb48be')
        return frame.to_ndarray(format='rgb48le').astype('int32')

for i, f in enumerate((24, 78, 138, 205, 276, 333, 408), 1):
    code = f'S{i:02}'
    leaf = Path(code) / f'B_{f:04}.png'
    paths = [package / '04_render' / leaf, repeat / leaf]
    assert not paths[0].samefile(paths[1])
    aa, bb = map(read, paths)
    d = np.abs(aa-bb)
    rows.append([code, f, *[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths],
                 round(d.mean(),5), int(d.max()), round(d.mean()/257,6)])
    print(code, f, rows[-1][-3:])
    assert d.mean() < 65 and d.max() < 1638, code
    sheet = Image.new('RGB', (1290,360),'#D6A55F')
    for k, p in enumerate(paths):
        with Image.open(p) as image:
            sheet.paste(image.resize((640,360),Image.Resampling.LANCZOS),(650*k,0))
    sheet.save(proof / (code+'.png'))
with (proof / 'compare.csv').open('w',encoding='utf8',newline='') as stream:
    out = csv.writer(stream)
    out.writerow(['shot','frame','master_sha256','second_sha256','mean_abs_16bit','peak_abs_16bit','mean_abs_8bit_equivalent'])
    out.writerows(rows)


