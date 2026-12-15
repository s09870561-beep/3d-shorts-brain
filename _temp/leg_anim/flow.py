import numpy as np, json
from PIL import Image
H="D:/3d shorts/_temp/leg_anim/final/f_%04d.png"; p=None; d=[]
for f in range(1,781):
    a=np.asarray(Image.open(H%f).convert("L").resize((135,240)),float); d.append(0. if p is None else float(np.abs(a-p).mean())); p=a
d[0]=d[1]; json.dump({"diff":d},open("D:/3d shorts/_temp/leg_anim/flow.json","w")); print(np.percentile(d,[50,90,99,100]).round(1),[i+1 for i in np.argsort(d)[-14:]])
