from PIL import Image
s=Image.new('RGB',(2000,1500)); R='../freefall/render_full/'
for i,(f,b) in enumerate(((177,(80,850,1080,1350)),(401,(80,950,1080,1450)),(49,(0,0,1000,500)))): s.paste(Image.open(f'{R}f{f:04d}.png').crop(b),(0,i*500)); s.paste(Image.open(f'cg{f}.png').crop(b),(1000,i*500))
s.save('cl.jpg',quality=92)
