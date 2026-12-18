from pathlib import Path
import os,base64
from assets import unpack
os.chdir(Path(__file__).resolve().parent)
unpack()
s=Path('page.html').read_text(encoding='utf8')
for k,f,t in [('video','base.mp4','video/mp4'),('strip','strip.jpg','image/jpeg'),('still','still.jpg','image/jpeg')]:
    s=s.replace('@'+k+'@','data:'+t+';base64,'+base64.b64encode(Path(f).read_bytes()).decode())
Path('preview.html').write_text(s,encoding='utf8')
