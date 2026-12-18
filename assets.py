"""Recover the three embedded assets without downloading any source footage."""
from pathlib import Path
import re,base64
def unpack():
    root=Path(__file__).resolve().parent
    data=(root/'index.html').read_bytes()
    for name,pattern in [('base.mp4',rb'src="data:video/mp4;base64,([^"]+)'),('strip.jpg',rb'url\(data:image/jpeg;base64,([^)]+)'),('still.jpg',rb'poster="data:image/jpeg;base64,([^"]+)')]:
        path=root/name
        if not path.exists():
            path.write_bytes(base64.b64decode(re.search(pattern,data)[1],validate=True))
if __name__=='__main__':
    unpack()
