# soften the two passes through the skin: short dissolves across the set changes (work on copies)
import shutil,os
from PIL import Image
H="half/f_%04d.png"; O="final/f_%04d.png"; os.makedirs("final",exist_ok=True)
for f in range(1,781): shutil.copyfile(H%f,O%f)
I=lambda f: Image.open(H%f).convert("RGB")
for f,g,a in ((257,256,.66),(258,256,.33),(652,656,.2),(653,656,.4),(654,656,.6),(655,656,.8)): Image.blend(I(f),I(g),a).save(O%f)
