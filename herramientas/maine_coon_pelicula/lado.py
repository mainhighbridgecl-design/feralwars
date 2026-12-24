"""lado.py escena t1,t2,... salida.jpg [columnas] : ANTES arriba y AHORA abajo en esos segundos de la escena ya filmada"""
import json,subprocess,sys,numpy as np,cv2
W,H=640,720
def tam(n):
    o=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f'/tmp/peli/v/{n}.avi'],capture_output=True,text=True).stdout.strip().split(','); return int(o[0]),int(o[1])
def leer(n):
    A,B=tam(n); x0=(A-W)//2; assert B==H
    d=json.load(open(f'/tmp/peli/e/{n}.json')); F=d.get('fps',30); largo=int(round(d['dura']*F)); p=subprocess.Popen(['ffmpeg','-v','error','-i',f'/tmp/peli/v/{n}.avi','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=10**8); vio=False; h=0
    while True:
        b=p.stdout.read(A*B*3)
        if len(b)<A*B*3: break
        c=np.frombuffer(b,np.uint8).reshape(B,A,3)[:,x0:x0+W]; m=c[::60,::60].reshape(-1,3).mean(0); mag=m[0]>215 and m[1]<45 and m[2]>215
        if mag: vio=True
        elif vio:
            if h<largo: yield h/F,c.copy(); h+=1
            else: break
    p.stdout.close(); p.terminate(); p.wait()
if __name__=='__main__':
    n=sys.argv[1]; T=[float(x) for x in sys.argv[2].split(',')]; co=int(sys.argv[4]) if len(sys.argv)>4 else len(T); fil=[]
    for v in 'an':
        L=[None]*len(T)
        for t,c in leer(f'c_{n}_{v}'):
            for i,q in enumerate(T):
                if L[i] is None and t>=q-1e-4: L[i]=cv2.cvtColor(c,cv2.COLOR_RGB2BGR)
        for i,x in enumerate(L):
            if x is None: x=np.zeros((H,W,3),np.uint8)
            cv2.putText(x,('ANTES ' if v=='a' else 'AHORA ')+'%.2f'%T[i],(8,30),0,.9,(0,0,0),5); cv2.putText(x,('ANTES ' if v=='a' else 'AHORA ')+'%.2f'%T[i],(8,30),0,.9,(255,255,255),2); L[i]=x
        fil.append(L)
    R=[]
    for k in range(0,len(T),co):
        for L in fil:
            f=L[k:k+co]; f+= [np.zeros_like(f[0])]*(co-len(f)); R.append(np.hstack(f))
    o=np.vstack(R); e=min(1,2400/o.shape[1]); o=cv2.resize(o,None,fx=e,fy=e,interpolation=cv2.INTER_AREA); cv2.imwrite(sys.argv[3],o,[1,86]); print(o.shape)
