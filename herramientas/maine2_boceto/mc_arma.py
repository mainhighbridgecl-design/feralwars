"""mc_arma.py el|ella [fino] [cara]: arma el personaje vestido (2 minutos), lo guarda en /tmp/maine2_boceto y le saca fotos en reposo. «cara»: rehace el campo de choque de la cabeza, si cambió."""
import sys; from mc_ver import *; import cloudpickle
q=sys.argv[1]; t0=time.time(); import maine2_vivo as MV2
MV2.quien(q); fino='fino' in sys.argv; m=MV2.construir(60 if fino else 36,*((.0135,.0095) if fino else (.020,.0135))); print('armado %.0f s'%(time.time()-t0),len(m.orden),'piezas')
PESOS={}
for n in m.orden:
    if n in m.blandas and m.piezas[n]['caras']: X=np.concatenate([np.asarray(c[0],float) for c in m.piezas[n]['caras']]); B_,w_=m.blandas[n](X); w_=np.asarray(w_,float); PESOS[n]=(list(B_),(w_/np.maximum(1e-9,w_.sum(1,keepdims=True))).astype(np.float32))
print('pesos %.0f s'%(time.time()-t0)); m.blandas={n:None for n in m.blandas}; import esfinge_huesos as EH_
fc=TMP + f'{q}_cam.pkl'
if os.path.exists(fc) and 'cara' not in sys.argv: CAM=EH_.Campo.__new__(EH_.Campo); CAM.__dict__.update(cloudpickle.load(open(fc,'rb')))
else: CAM=EH_.campo_cabeza(m,{n:m.piezas[n]['pivote'] for n in m.orden}); cloudpickle.dump(dict(o=CAM.o,h=CAM.h,n=CAM.n,D=CAM.D,g=CAM.g),open(fc,'wb'))
print('campo %.0f s'%(time.time()-t0))
cloudpickle.dump(dict(m=m,PESOS=PESOS,CAM=dict(o=CAM.o,h=CAM.h,n=CAM.n,D=CAM.D,g=CAM.g),S={k:v for k,v in MV2.S.items() if not callable(v) and k not in('F0','F2','base2','_R','masa','manto')},EJES_MANO=dict(MV2.EJES_MANO),EJE_OJO=dict(MV2.EJE_OJO),EJE_COM=dict(MV2.EJE_COM),FALDA=dict(MV2.FALDA),CAPA=dict(MV2.CAPA)),open(TMP + f'{q}.pkl','wb'))
va=MV2.se_ven({r:'normal' for r in MV2.RANURAS}); t=tris(m,va); np.savez(TMP + f'{q}_ropa.npz',*t); print('tris',len(t[0]),'caja',t[0].reshape(-1,3).min(0).round(2),t[0].reshape(-1,3).max(0).round(2),'%.0f s'%(time.time()-t0))
W,Hh=640,860; f=[foto(t,g,3.0,1.25,W,Hh) for g in (10,-42,150,184)]; o=Image.new('RGB',(W*4,Hh)); [o.paste(x,(i*W,0)) for i,x in enumerate(f)]; o.save(TMP + f'{q}_ropa.jpg',quality=90); print('listo %.0f s'%(time.time()-t0))
