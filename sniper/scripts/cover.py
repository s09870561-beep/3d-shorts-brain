from PIL import Image,ImageDraw,ImageFont,ImageFilter
R="D:/3d shorts/";F=R+"_temp/sniper/fonts/Montserrat-ExtraBold.ttf"
def cover(n,out,lines,y0):
    im=Image.open(R+f"sniper/final_frames/f_{n:04d}.png").convert("RGB"); sh=Image.new("L",im.size,0); d=ImageDraw.Draw(sh); y=y0; P=[]
    for t,s,c in lines:
        f=ImageFont.truetype(F,s); b=d.textbbox((0,0),t,font=f,stroke_width=8); x=(1080-(b[2]-b[0]))//2-b[0]; P.append((t,f,c,x,y-b[1])); d.text((x+4,y-b[1]+12),t,font=f,fill=210,stroke_width=14,stroke_fill=210); y+=b[3]-b[1]+14
    im.paste((8,6,5),(0,0),sh.filter(ImageFilter.GaussianBlur(16))); d=ImageDraw.Draw(im)
    for t,f,c,x,y in P: d.text((x,y),t,font=f,fill=c,stroke_width=8,stroke_fill=(20,20,20))
    im.save(out,quality=95)
L=[("HITS YOU IN",96,(255,255,255)),("9 SECONDS",142,(255,201,46))]
cover(56,R+"sniper/sniper_COVER_1080x1920.jpg",L,1250)
