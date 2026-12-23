"""pega.py salida.jpg a b c : junta tiras una debajo de otra"""
import sys
from PIL import Image
a=[Image.open('/tmp/lobo/%s.jpg'%i) for i in sys.argv[2:]]; o=Image.new('RGB',(max(q.width for q in a),sum(q.height for q in a))); y=0
for q in a: o.paste(q,(0,y)); y+=q.height
o.save('/tmp/lobo/'+sys.argv[1],quality=86); print(o.size)
