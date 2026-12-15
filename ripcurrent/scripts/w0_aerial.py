"""USGS NAIP aerial (public domain) of Panama City Beach, rotated so the shoreline is horizontal, sea at the bottom. usage: w0_aerial.py name ovx ovy size_m px"""
import sys,math,urllib.request,urllib.parse,io
from PIL import Image
U="https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage?"
R=6378137.;mx=lambda lo:math.radians(lo)*R;my=lambda la:math.log(math.tan(math.pi/4+math.radians(la)/2))*R
X0,X1,Y0,Y1=mx(-85.90),mx(-85.74),my(30.17),my(30.25);K=math.cos(math.radians(30.21))
n,ox,oy,S,P=sys.argv[1],*map(float,sys.argv[2:6]);P=int(P)
cx=X0+(X1-X0)*ox/1600;cy=Y1-(Y1-Y0)*oy/920;h=S*1.45/K/2;PP=int(P*1.45)
T=2;o=Image.new("RGB",(PP,PP))
for i in range(T):
    for j in range(T):
        w=2*h/T;bb=(cx-h+i*w,cy+h-(j+1)*w,cx-h+(i+1)*w,cy+h-j*w);q=PP//T
        u=U+urllib.parse.urlencode(dict(bbox=",".join(map(str,bb)),bboxSR=3857,imageSR=3857,size=f"{q},{q}",format="jpg",compressionQuality=95,bandIds="0,1,2",f="image",interpolation="RSP_CubicConvolution"))
        for k in range(4):
            try:o.paste(Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=90).read())).convert("RGB"),(i*q,j*q));break
            except Exception as e:print("retry",e)
ang=math.degrees(math.atan2(918-275,1030));r=o.rotate(ang,Image.BICUBIC);c=PP//2;r=r.crop((c-P//2,c-P//2,c+P//2,c+P//2));r.save(n+".png");r.resize((700,700)).save("_"+n+".jpg");print(n,r.size,S/P,"m/px")
