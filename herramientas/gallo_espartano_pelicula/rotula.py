import sys; sys.argv=['x','nada']; sys.path.insert(0,'/tmp/gallo')
import lamina as LA, math; from PIL import Image, ImageDraw
im=Image.open('/tmp/gallo/L/familia.png').convert('RGB'); W,H=im.size; k=H/(2*20*math.tan(math.radians(13.4/2))); d=ImageDraw.Draw(im)
for n,x,z,c in (('Ratón ladrón',-3.95,.6,0),('Erizo espadachín',-2.85,.5,0),('Maine Coon',-1.50,.2,0),('GALLO ESPARTANO',.62,0,1),('Su tropa',2.05,.9,0),('Búho hechicero',3.50,.1,0)):
    px=W/2+(x-.08)*k*20/(20-z); f=LA.F(LA.C9,50) if c else LA.mo(27,700); d.text((px,H-62),n,font=f,fill=LA.OR if c else LA.TX,anchor='mm',stroke_width=4,stroke_fill=(30,24,48))
im.save('/tmp/gallo/Gallo_Espartano_5_Junto_a_los_demas.jpg',quality=90); im.crop((0,960,2400,1130)).save('/tmp/gallo/ro.jpg')
