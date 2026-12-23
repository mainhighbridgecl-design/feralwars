"""hoja.py salida.jpg cols desde hasta paso : plancha de los cuadros ya filmados"""
import sys, cv2, os, numpy as np
sal, co, a, b, p = sys.argv[1], *[int(x) for x in sys.argv[2:6]]; L = [n for n in range(a, b, p) if os.path.exists('/tmp/ev/g_%04d.jpg' % n)]; W, H = 640, 360; f = (len(L) + co - 1)//co; o = np.zeros((f*H, co*W, 3), np.uint8)
for j, n in enumerate(L): im = cv2.resize(cv2.imread('/tmp/ev/g_%04d.jpg' % n), (W, H), interpolation=cv2.INTER_AREA); cv2.putText(im, '%.1f' % (n/30), (6, 18), cv2.FONT_HERSHEY_SIMPLEX, .5, (255, 255, 255), 1, cv2.LINE_AA); o[j//co*H:(j//co + 1)*H, j % co*W:(j % co + 1)*W] = im
cv2.imwrite(sal, o, [cv2.IMWRITE_JPEG_QUALITY, 82]); print(len(L))
