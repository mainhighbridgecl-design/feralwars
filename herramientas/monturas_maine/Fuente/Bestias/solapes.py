"""Prueba a 60 Hz de cruces externos. Ejecutar con Blender y la escena editable abierta."""
import bpy, json, sys, collections
from mathutils.bvhtree import BVHTree
ob=bpy.data.objects
sc=bpy.context.scene
ext=[p+s+'_'+n for p in ['del','tra'] for s in 'DI' for n in ['brazo','ante','corvejon','pie'] if p+s+'_'+n in ob]
fijos=['estribo_d','estribo_i','silla','manta_i','manta_d']+[o.name for o in sc.objects if o.name.startswith(('placa_','ala_'))]
partes=fijos+ext
V={o:[v.co.copy() for v in ob[o].data.vertices] for o in partes}
F={o:[tuple(t.vertices) for t in ob[o].data.polygons] for o in partes}
pares=[]
for i,a in enumerate(ext):
 for b in fijos:
  # La manta está sobre la grupa por construcción. Sólo se controla su borde contra el miembro anterior.
  if a.startswith('tra') and b.startswith('manta'):continue
  pares.append((a,b))
 for b in ext[:i]:
  if a[:4]!=b[:4]:pares.append((a,b))
def medir(fases):
 cruces=collections.defaultdict(list)
 for i in fases:
  sc.frame_set(i)
  bv={}
  for o in partes:
   m=ob[o].matrix_world.copy()
   bv[o]=BVHTree.FromPolygons([m@v for v in V[o]],F[o],all_triangles=True)
  for a,b in pares:
   c=bv[a].overlap(bv[b])
   if len(c):cruces[a+' x '+b].append((i,len(c)))
 for k,x in sorted(cruces.items()):print(k, len(x),'fotogramas. Pico',max(x,key=lambda z:z[1]))
 return dict(cruces)
todo={}
for n,r in [('Carrera',range(1,31)),('Trote',range(61,101)),('Transicion',range(141,381)),('Vuelo',range(2193,2553))]:
 if r.start>sc.frame_end:continue
 print(n,len(r))
 todo[n]=medir(r)
with open(sys.argv[-1],'w') as f:json.dump(todo,f)
