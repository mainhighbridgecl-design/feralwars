"""Lince real V, Feral Wars. Python 3 con NumPy. Ejes de Godot, Y arriba y Z hacia delante."""
from math import *
import numpy as np, random, sys,json,struct
from pathlib import Path
def V(v):return np.asarray(v,float)
def n(v):return v/max(np.linalg.norm(v),1e-9)
def rgb(c):return V([int(c[j:j+2],16)/255 for j in (0,2,4)]) if isinstance(c,str) else V(c)
seed=random.Random(145)
X,Y,Z=np.eye(3)
skin,sun,honey,umber,brown,deep,dark='B77640 DC9952 F3B967 95502A 663622 39222A 201924'.split()
cream,ivory,sand,black='FFEACA FFF6DE E6BD90 14111A'.split()
gold,high,bright,bronze,navy,steel,ink,azure,teal,sea,jewel,aqua='E4A24B FFDA80 FFF3BA 955128 213558 5074A0 11233B 325586 126767 218583 40E7CF 95FFF0'.split()
leather,hide,tan='7C4329 46242A BE7B3D'.split()
nodes={}
def use(k):
 global cur
 cur=nodes[k]
def node(k,o=(0,0,0),p=None):
 nodes[k]=[V(o),p,[],[],[]];use(k)
def tri(a,b,c,color,out,sm=0,ct=None):
 a,b,c=map(V,(a,b,c))
 N=np.cross(b-a,c-a)
 if N@N<1e-16:return
 N=n(N)
 if N@out<0:b,c=c,b;N=-N
 cur[2].extend(x-cur[0] for x in (a,b,c))
 cur[3].extend([n(N*(1-sm)+n(x-ct)*sm) for x in (a,b,c)] if sm else [N]*3)
 cur[4].extend([rgb(color)*seed.uniform(.962,1.034)]*3)
def clr(c,i,j=0,v=Y):return c(i,j,v) if callable(c) else c[i%len(c)] if isinstance(c,list) else c
def loft(pts,col,K=12,ax=Z,u=X,sm=.2):
 C=[V(p[:3]) for p in pts];R=[]
 for i,p in enumerate(pts):
  t=n(C[min(i+1,len(C)-1)]-C[max(i-1,0)]) if ax is None else ax
  v=n(np.cross(t,u if abs(t@u)<.97 else (Y if abs(t@Y)<.97 else Z)))
  w=np.cross(v,t)
  R.append([C[i]+w*p[3]*cos(2*pi*j/K)+v*p[4]*sin(2*pi*j/K) for j in range(K)])
 for i,(r,s) in enumerate(zip(R,R[1:])):
  ct=(C[i]+C[i+1])*.5
  for j in range(K):
   a,b,c,d=r[j-1],r[j],s[j],s[j-1]
   out=(a+b+c+d)/4-ct;cc=clr(col,i,j,out)
   if (i+j)%2:a,b,c,d=b,c,d,a
   tri(a,b,c,cc,out,sm,ct);tri(c,d,a,cc,out,sm,ct)
 for j in range(K):
  for i,k in [(0,1),(-1,-2)]:tri(C[i],R[i][j],R[i][j-1],clr(col,i),C[i]-C[k])
def egg(o,dim,col,K=10,H=6):
 a,b,c=dim
 loft([(*(V(o)-Y*b*cos(i*pi/H)),a*sin(i*pi/H),c*sin(i*pi/H)) for i in range(H+1)],col,K,Y,X,.42)
def tube(P,r,c,K=7,u=X):
 if np.isscalar(r):r=[r]*len(P)
 loft([(*x,a,a) for x,a in zip(P,r)],c,K,None,u,.18)
def tuft(a,b,w,c,d=None,h=(0,0,0),u=X,f=.65):
 a,b=V(a),V(b);q=.55*a+.45*b+V(h)
 loft([(*a,w*.74,w*f*.82),(*q,w,w*f),(*b,0,0)],[c,d or c],6,None,u,0)
def face(points,col,out=Z,d=.01):
 P=list(map(V,points));m=sum(P)/len(P)+n(out)*d
 for i,a in enumerate(P):tri(a,P[i-1],m,clr(col,i),out)
def gem(c,w,h,N=Z,u=X):
 c=V(c)
 for i,(r,z,dep,cl) in enumerate([(1,0,.42,[gold,bronze,gold,high]),(.76,.25,.31,ink),(.56,.39,.44,[jewel,teal,sea,aqua])]):
  face([c+N*z*w+v*r for v in (Y*h,u*w,-Y*h,-u*w)],cl,N,w*dep)
def ring(c,r,t,col,N=Z,K=18):
 u=X if abs(X@N)<.8 else Z;v=np.cross(N,u)
 tube([c+r*(u*cos(i*2*pi/K)+v*sin(i*2*pi/K)) for i in range(K+1)],t,col,6,N)
def write(path):
 B=bytearray();A=[];W=[];O=[];M=[]
 def data(v):
  a=np.asarray(v,dtype='<f4');W.append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,target=34962));B.extend(a.tobytes())
  A.append(dict(bufferView=len(W)-1,componentType=5126,type='VEC3',count=len(a),min=a.min(0).tolist(),max=a.max(0).tolist()));return len(A)-1
 for k,(o,p,v,m,c) in nodes.items():
  b=dict(name=k,translation=(o-nodes[p][0] if p else o).tolist())
  if k in ['parpados','garganta']:b['scale']=[1,.002,1]
  kids=[i for i,s in enumerate(nodes.values()) if s[1]==k]
  if kids:b['children']=kids
  if v:
   b['mesh']=len(M);c=np.clip(V(c),0,1);linear=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
   M.append(dict(name=k,primitives=[dict(attributes=dict(POSITION=data(v),NORMAL=data(m),COLOR_0=data(linear)),material=0)]))
  O.append(b)
 D=dict(asset=dict(version="2.0",generator="Feral Wars | Lince real V"),scene=0,scenes=[dict(nodes=[i for i,s in enumerate(nodes.values()) if not s[1]])],nodes=O,materials=[dict(name="Lince",doubleSided=True,pbrMetallicRoughness=dict(roughnessFactor=.8,metallicFactor=0))],meshes=M,accessors=A,bufferViews=W,buffers=[dict(byteLength=len(B))])
 j=json.dumps(D,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 Path(path).write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(j)+len(B),len(j),0x4e4f534a)+j+struct.pack('<2I',len(B),0x004e4942)+B)
 print('Nodos',len(O),'triángulos',sum(len(a[2])//3 for a in nodes.values()))
def S(x,y,z):return V((s*x,y,z))
node('cuerpo',(0,1.02,0))
contorno=[(0,.94,-1.135,.052,.112),(0,.94,-1.04,.304,.26),(0,.94,-.78,.445,.335),(0,.951,-.54,.427,.316),(0,.947,-.27,.359,.282),(0,.92,0,.346,.30),(0,.944,.24,.375,.354),(0,.98,.49,.467,.456),(0,1.02,.714,.445,.448),(0,1.019,.92,.32,.365),(0,1.015,1.025,.171,.18)]
tono=lambda i,j,v:cream if v[1]<-.235 else sand if v[1]<-.15 else [sun,skin,skin,skin,skin,sun][j%6]
# Costillas y pelvis se deslizan bajo el faldón, con solape bajo el vientre.
loft([(0,.96,-.65,.27,.18),*contorno[3:7],(0,.98,.49,.34,.285)],tono,16,sm=.35)
node('grupa',(0,.975,-.46),'cuerpo')
loft([*contorno[:5],(0,.944,-.05,.267,.212)],tono,16,sm=.35)
node('pecho',(0,1.04,.4),'cuerpo')
loft([(0,.934,.00,.244,.19),*contorno[6:]],tono,16,sm=.35)
loft([(0,1.13,.492,.354,.276),(0,1.165,.692,.452,.40),(0,1.22,.855,.438,.36),(0,1.29,1.016,.375,.338),(0,1.35,1.155,.27,.28)],lambda i,j,v:sun if v[1]>0 else cream,14)
for s,L in [(1,'D'),(-1,'I')]:
 use('pecho')
 for k in range(4):
  for j in range(3):
   x=.236+j*.067-.015*k;y=1.42-k*.118+j*.023;z=1.045-k*.021-j*.093
   tuft(S(x-.048,y,z-.077),S(x+.092+.024*(j%2),y-.144-.043*(k%2),z-.22),.093,[sun,skin,honey][j] if k<2 else cream,[honey,sun,skin][j] if k<2 else sand,S(.03,.016,0),Z,.84)
 use('grupa')
 for j in range(4):
  z=-1.078+.093*j;x=[.232,.338,.397,.415][j]
  tuft(S(x-.035,1.095,z+.083),S(x+.022,.942-.052*(j%2),z),.068,umber,brown,S(.012,.014,-.009),Z,.55)
 for front in [True,False]:
  t=('del' if front else 'tra')+L
  a=S(.306,1.033,.633) if front else S(.302,.98,-.719)
  b=S(.307,.605,.413) if front else S(.305,.66,-.453)
  c=S(.31,.154,.655) if front else S(.31,.372,-.838)
  p=S(.31,.154,.655 if front else -.739)
  node(t+'_brazo',a,'pecho' if front else 'grupa')
  loft([(*(a+Y*.265),.059,.102),(*(a+Y*.155),.166,.22),(*(a-Y*.061),.203,.245 if front else .281),(*(a*.48+b*.52),.184,.211),(*b,.146,.157),(*(b-Y*.105),.079,.088)],lambda i,j,v:[skin,sun,skin,honey,sun,skin,sun,sun,skin,skin,skin,sun][j%12],12,-Y,sm=.34)
  for j in range(3):
   h=a*.75+b*.25+Z*.105*(j-1)
   tuft(h+S(.144,.107,-.039),h+S(.163,-.075-((j+1)%2)*.08,-.012),.047,brown,umber,S(.04,.015,.018),Z,.46)
  for j in range(4):
   h=(b*.55+a*.45)+S(.173,.071*sin(j*5.4),.078*cos(j*1.76))
   egg(h,(.023,.026,.019),brown,6,4)
  node(t+'_ante',b,t+'_brazo')
  if front:
   loft([(*(b+Y*.098),.097,.124),(*b,.146,.144),(*(b*.52+c*.48),.118,.117),(*c,.112,.114)],[skin,sun,sand],10,-Y)
   wear,low=b*.768+c*.232,b*.29+c*.71
  else:
   loft([(*(b+Y*.086),.1,.128),(*b,.148,.128),(*(b*.55+c*.45),.137,.133),(*c,.091,.104),(*(c-Y*.049),.073,.067)],[skin,sun,skin,sun],10,None)
   node(t+'_corvejon',c,t+'_ante')
   tube([c+Y*.047,c,c*.42+p*.58,p],[.063,.112,.107,.109],[skin,sun,cream],10)
   wear,low=c*.88+p*.12,c*.3+p*.70
  g=low-wear
  tube([wear-g*.065,wear,wear+g*.135,low-g*.17,low,low+g*.075],[.132,.141,.139,.126,.129,.117],[bronze,high,navy,gold,bronze],10)
  gem((wear+low)/2+S(.132,0,0),.044,.056 if front else .043,X*s,Z)
  node(t+'_pie',p,t+('_ante' if front else '_corvejon'))
  loft([(*(p+Y*.084),.094,.104),(*(p+S(0,-.027,.018)),.146,.158),(*(p+S(0,-.106,.043)),.153,.165),(*(p+S(0,-.154,.038)),.124,.136)],[cream,sand,deep],12,-Y)
  for k in [-1,0,1]:
   toe=p+S(.102*k,-.072,.171-.028*abs(k))
   loft([(*(toe+Y*.067),.033,.037),(*(toe+Y*.015),.069,.085),(*(toe-Y*.048),.075,.087),(*(toe-Y*.082),.057,.069)],[cream,ivory,brown],8,-Y,sm=.35)
   tuft(toe+Z*.048-Y*.025,toe+Z*.106-Y*.064,.021,sand,cream)
  use('cuerpo')
# Cola corta, inserción alta, caída oblicua y punta negra de contorno redondeado.
P=[(0,1.054,-1.042),(0,1.026,-1.195),(0,.953,-1.296),(0,.865,-1.378),(0,.773,-1.432)]
prev='grupa'
for i,name in enumerate(['cola','cola_media','cola_punta','borla']):
 a,b=V(P[i]),V(P[i+1]);D=b-a
 node(name,a,prev);prev=name
 w=[.105,.119,.125,.118][i]
 def color_cola(j,k,v):
  if i==3:return black if j>=2 else dark
  if i==2 and j>=2:return dark
  return cream if v[1]<-.016 else (skin if i==0 or k%5==0 else sun)
 loft([(*(a-.48*D),w*.62,w*.67),(*a,w,w),(*(a+D*.52),w*1.015,w),(*b,w*(.7 if i==3 else .94),w*(.72 if i==3 else .95)),(*(b+.39*D),w*.15,w*.13)],color_cola,12,None)
 for j in range(9):
  t=2*pi*j/9
  Q=V([sin(t),cos(t),-(D[1]/D[2])*cos(t)]);Q=n(Q)
  co=(dark if i>=2 else (cream if Q[1]<-.15 else [skin,sun,honey][j%3]))
  tip=b+D*(.1+.086*(j%3))+Q*w*(.67 if i==3 else 1.04)
  tuft(a+Q*w*.695,tip,.043,co,black if i>=2 else co,Q*.027,Y if abs(Q[0])>.5 else X)
# Máscara del lince. Los ojos y las manchas siguen la curva lateral del cráneo.
node('cabeza',(0,1.322,.953),'pecho')
loft([(0,1.373,.83,.10,.142),(0,1.405,.945,.306,.287),(0,1.416,1.119,.446,.374),(0,1.412,1.288,.458,.362),(0,1.411,1.403,.398,.309),(0,1.412,1.462,.348,.276),(0,1.412,1.52,.221,.213),(0,1.407,1.552,.103,.121)],lambda i,j,v:cream if v[1]<-.187 else (sand if v[1]<-.125 else sun),16,sm=.4)
# La mandíbula pivota por detrás del hocico. Paladar, lengua y colmillos son geometría.
node('mandibula',(0,1.207,1.345),'cabeza')
egg((0,1.15,1.502),(.183,.081,.152),cream,14,8)
egg((0,1.186,1.533),(.166,.049,.123),'45212C',14,6)
egg((0,1.209,1.578),(.11,.027,.095),'D6646D',12,6)
tube([(0,1.235,1.542),(0,1.232,1.633)],[.007,.001],'963853',5)
for s in [1,-1]:
 tube([S(.133,1.177,1.599),S(.137,1.207,1.608),S(.129,1.248,1.609)],[.023,.02,.001],ivory,7)
node('garganta',(0,1.212,1.541),'cabeza')
egg((0,1.101,1.537),(.171,.157,.089),'361B28',14,7)
use('cabeza')
egg((0,1.223,1.548),(.168,.038,.10),'4B2026',12,6)
for s in [-1,1]:
 tube([S(.132,1.235,1.625),S(.136,1.183,1.637),S(.126,1.119,1.626)],[.034,.026,.001],ivory,9)

egg((0,1.323,1.51),(.135,.131,.105),honey,12,6)
tuft((0,1.583,1.446),(0,1.347,1.607),.087,sun,honey,(0,-.005,.022))
for s,L in [(1,'a'),(-1,'b')]:
 for x,y,z,x2,y2,z2,w,c,d in [
 (.315,1.577,1.247,.501,1.531,1.014,.105,skin,sun),
 (.344,1.498,1.243,.55,1.437,1.073,.113,brown,deep),
 (.356,1.423,1.308,.58,1.304,1.092,.124,skin,sun),
 (.39,1.34,1.249,.578,1.18,1.042,.124,umber,brown),
 (.302,1.366,1.347,.539,1.16,1.231,.126,sand,cream),
 (.276,1.298,1.331,.498,1.041,1.184,.149,cream,sand),
 (.181,1.248,1.377,.4,.982,1.233,.125,ivory,cream),
 (.098,1.236,1.37,.221,.958,1.256,.134,cream,sand),
 (.303,1.389,1.42,.538,1.33,1.286,.072,brown,deep),
 (.273,1.367,1.424,.454,1.24,1.357,.094,cream,ivory),
 (.166,1.301,1.47,.328,1.097,1.389,.088,cream,sand)]:
  tuft(S(x,y,z),S(x2,y2,z2),w,c,d,S(.042,.005,.034),Y,.82)
 for j in range(3):
  z=1.115+.096*j
  tuft(S(.279,1.674,z),S(.452,1.496-j*.015,z+.042),.054,brown,deep,S(.024,.028,.006),Z,.70)
 def O(x,y,d=0):return S(x,y,1.616-.398*x+d)
 def plate(P,d,c,h=.002):face([O(x,y,d) for x,y in P],c,S(.39,0,1),h)
 plate([(.072,1.444),(.136,1.505),(.268,1.541),(.334,1.503),(.301,1.365),(.143,1.334),(.094,1.364)],-.012,cream)
 node('ojo_'+L,O(.198,1.442,.002),'cabeza')
 plate([(.077,1.437),(.116,1.481),(.224,1.532),(.343,1.543),(.315,1.474),(.266,1.403),(.163,1.38),(.088,1.397)],.004,black)
 plate([(.102,1.432),(.16,1.468),(.235,1.49),(.295,1.493),(.287,1.459),(.251,1.42),(.161,1.398),(.122,1.402)],.010,ivory)
 node('iris_'+L,O(.193,1.444,.018),'ojo_'+L)
 plate([(.118,1.43),(.16,1.469),(.235,1.493),(.263,1.491),(.264,1.441),(.245,1.413),(.172,1.395),(.128,1.403)],.015,'0C363A')
 plate([(.132,1.43),(.172,1.47),(.231,1.483),(.252,1.467),(.24,1.431),(.202,1.41),(.165,1.405),(.14,1.412)],.019,['108778','15605F','128A80','31DCC0','B6FFDC','98FDD9','51D6AA','138C7F'])
 node('pupila_'+L,O(.196,1.444,.026),'iris_'+L)
 plate([(.183,1.47),(.206,1.481),(.218,1.448),(.2,1.41),(.185,1.418),(.174,1.451)],.026,black)
 use('iris_'+L)
 egg(O(.222,1.461,.04),(.016,.016,.01),ivory,7,4)
 egg(O(.163,1.423,.031),(.007,.007,.005),aqua,6,4)
 node('ceja_'+L,O(.21,1.548,.0),'cabeza')
 plate([(.072,1.463),(.135,1.555),(.27,1.599),(.374,1.567),(.232,1.53)],-.006,brown,.01)
 plate([(.125,1.513),(.242,1.589),(.337,1.559),(.226,1.548)],.001,honey)
 use('cabeza')
 plate([(.091,1.4),(.184,1.375),(.107,1.328)],.009,deep)
 tuft(S(.057,1.453,1.532),S(.148,1.693,1.404),.045,brown,umber,S(.004,.019,.016))
 egg(S(.103,1.272,1.581),(.142,.1,.103),ivory,12,7)
 for x,y,z in [(.102,1.292,1.684),(.151,1.267,1.678),(.103,1.241,1.68),(.193,1.287,1.659)]:
  egg(S(x,y,z),(.010,.009,.006),umber,6,3)
 tube([S(0,1.244,1.672),S(.063,1.203,1.652),S(.127,1.196,1.637),S(.183,1.223,1.625)],[.009,.013,.009,.003],deep,6)
 node('bigote_'+L,S(.154,1.26,1.648),'cabeza')
 for i in range(3):
  tube([S(.154,1.294-.036*i,1.658),S(.373,1.321-.071*i,1.635-.036*i),S(.574-.024*i,1.358-.102*i,1.508-.037*i)],[.008,.005,.0008],cream,4,Y)
 node('oreja_'+L,S(.263,1.64,1.111),'cabeza')
 loft([(*S(.247,1.546,1.124),.17,.137),(*S(.294,1.735,1.127),.144,.094),(*S(.369,1.909,1.102),.07,.062),(*S(.419,2.008,1.078),.014,.013)],[skin,umber,dark],9,Y)
 face([S(.129,1.629,1.205),S(.238,1.809,1.198),S(.418,2.014,1.116),S(.431,1.75,1.187),S(.394,1.635,1.224)],deep,Z,.025)
 face([S(.184,1.662,1.234),S(.253,1.791,1.223),S(.39,1.954,1.15),S(.394,1.726,1.22),S(.363,1.673,1.239)],['B45540','D27659','EE9670','D9795B','A84E43'],Z,.012)
 for j in range(3):
  tuft(S(.242+j*.058,1.646,1.198),S(.30+.067*j,1.841-.049*j,1.259),.052,sand,cream,S(-.005,0,.042))
 use('oreja_'+L)
 node('pincel_'+L,S(.38,1.93,1.1),'oreja_'+L)
 for j in range(3):
  tuft(S(.399-.019*j,1.948-.021*j,1.091),S(.506-.013*j,2.18-.033*j,.98+.072*j),.032,dark,black,S(.014,.018,.002),Z,.61)
 use('oreja_'+L)
 face([S(.206,1.733,1.042),S(.354,1.88,1.019),S(.386,1.742,1.03),S(.275,1.703,1.021)],cream,-Z,.008)
 use('cabeza')
tube([(0,1.278,1.68),(0,1.24,1.673)],.009,deep,5)
face([(-.088,1.355,1.66),(-.054,1.374,1.665),(.054,1.374,1.665),(.088,1.355,1.66),(.06,1.311,1.687),(0,1.273,1.697),(-.06,1.311,1.687)],deep,Z,.044)
face([(-.075,1.352,1.681),(0,1.368,1.698),(.075,1.352,1.681),(.022,1.299,1.709),(-.022,1.299,1.709)],['E68F78','D97968','A94545','8B3A3C','C56054'],Z,.027)
for s in [-1,1]:egg((.053*s,1.329,1.701),(.02,.012,.013),deep,7,4)
node('parpados',(0,1.44,1.48),'cabeza')
for s in [-1,1]:
 P=lambda x,y:V([x*s,y,1.647-.398*x])
 tube([P(.076,1.436),P(.144,1.456),P(.215,1.462),P(.287,1.451),P(.338,1.436)],[.005,.015,.017,.013,.003],deep,8,Y)
# Guarnición de gala. Dar espacio a las botas y a la cola.
use('cuerpo')
loft([(0,1.17,-.615,.175,.069),(0,1.199,-.405,.354,.112),(0,1.17,-.158,.365,.119),(0,1.194,.118,.35,.143),(0,1.216,.366,.291,.12)],[teal,navy,teal,leather])
loft([(0,1.299,-.321,.175,.10),(0,1.294,-.247,.29,.095),(0,1.271,-.055,.276,.064),(0,1.285,.143,.25,.081),(0,1.338,.238,.168,.111)],[leather,tan,leather,hide],14)
for s in [-1,1]:
 use('cuerpo')
 node('manta_d' if s>0 else 'manta_i',S(.253,1.26,-.32),'cuerpo')
 # Manta índigo, caída turquesa con galón de dos tonos
 def paño(P,C,normal=X):
  face(P,C,normal*s,.006)
  tube(P+[P[0]],.014,gold,6,normal)
 def D(x,y,z):return S(x,y,z)
 for j in range(2):
  t=-.28-.15*j;q=.019*j
  P=[S(.265+q,1.26,t-.26),S(.23+q,1.29,t+.27),S(.37+q,1.151,t+.27),S(.429+q,.925,t+.247),S(.475+q,.807,t),S(.481+q,.923,t-.265),S(.405+q,1.148,t-.27)]
  if j==0: P[4][1]-=.064
  paño(P,navy if not j else teal)
  if j:
   tube([S(.508,.967,t-.244),S(.503,.848,t),S(.461,.964,t+.229)],.01,high,5,X)
   gem(S(.508,1.015,t),.078,.105,s*X,Z)
   tube([S(.493,.803,t),S(.493,.744,t),S(.497,.674,t)],[.009,.021,.042],[high,teal],7)
 use('cuerpo')
 # Faldón, cincha y pomo
 tube([S(.181,1.31,-.29),S(.346,1.205,-.31),S(.408,.994,-.259),S(.356,.744,-.233),S(.18,.66,-.211)],.049,hide,8)
 tube([S(.038,1.397,.226),S(.208,1.351,.186),S(.308,1.202,.083),S(.405,1.156,-.097)],.037,leather,9)
 tube([S(.032,1.422,.226),S(.198,1.379,.181),S(.273,1.268,.14)],.016,gold)
 # Estribo. Talón libre, base bajo los dedos
 tube([S(.304,1.232,.112),S(.441,1.236,.147),S(.531,1.211,.192)],.035,leather,8)
 E=[S(.416,.976,.204),S(.428,1.127,.196),S(.534,1.225,.201),S(.648,1.128,.201),S(.654,.976,.205)]
 tube(E,.019,gold,7)
 tube([S(.414,.971,.203),S(.658,.971,.203)],.031,bronze,8,Y)
 tube([S(.414,.964,.224),S(.658,.964,.224)],.015,high,8,Y)
 use('pecho')
 # Placas de la cruz y petral. Se estrechan hacia abajo.
 for j in [1,0]:
  y=1.218-j*.144;z=.627-j*.014;x=.524+j*.019
  plate=[S(x-.174,y+.145,z+.113),S(x-.144,y+.162,z-.09),S(x-.073,y+.056,z-.204),S(x-.039,y-.069,z-.231),S(x+.021,y-.149,z+.01),S(x-.03,y-.067,z+.205),S(x-.071,y+.066,z+.19)]
  # Dos láminas que se superponen como tejas. Se abren bajo el hombro y dejan libre el codo.
  for p in plate:
   p[0]=s*(.694-.48*(p[1]-.93)-.033*j)
  face(plate,[steel,azure,navy,ink,navy,azure,steel],s*X,.085)
  tube(plate+[plate[0]],.018 if not j else .013,gold,6,X)
  a,b,c=plate[3:6]
  tube([p+S(.031,.044,.0) for p in (a,b,c)],.009,high,6,X)
 gem(S(.646,1.219,.63),.073,.092,X*s,Z)
 tube([S(.421,1.242,.751),S(.401,1.027,.891),S(.244,.89,1.016),S(0,.796,1.051)],.063,navy,9)
 tube([S(.425,1.199,.821),S(.4,1.008,.952),S(.24,.861,1.069),S(0,.764,1.104)],.015,gold,7)
 for j in range(3):
  x=.037+j*.074
  tuft(S(x,.91,1.003-j*.017),S(x*1.29,.572+.041*j,.935-.015*j),.085,cream,sand,S(.012,0,.051))
 # Trenzado en las sienes, filigrana y anillas
 use('cabeza')
 A=[S(0,1.645,1.494),S(.186,1.674,1.437),S(.319,1.63,1.379),S(.387,1.554,1.294),S(.452,1.493,1.207),S(.482,1.37,1.131)]
 tube(A,.031,navy,7)
 tube([p+V([s*.017,.019,.017]) for p in A],.011,high)
 tube([p+V([s*.017,-.019,.017]) for p in A],.01,gold)
 face([S(.006,1.62,1.546),S(.14,1.679,1.471),S(.203,1.742,1.383),S(.036,1.701,1.465)],[gold,high,gold,bronze],Z,.015)
 ring(S(.497,1.354,1.109),.061,.015,high,X)
 gem(S(.48,1.459,1.213),.04,.055,s*X,Z)
 use('cuerpo')
use('pecho')
gem(V([0,.84,1.108]),.129,.164)
use('cuerpo')
egg((0,1.427,.245),(.069,.044,.052),gold)
use('cabeza')
gem(V([0,1.656,1.534]),.09,.118)
if __name__=='__main__':write(sys.argv[1])
