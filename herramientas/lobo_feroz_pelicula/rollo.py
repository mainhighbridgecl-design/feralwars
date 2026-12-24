"""rollo.py salida.jpg desde hasta paso [cols] : cuadros ya filmados, en una plancha"""
import sys, cv2, os, numpy as np
s, a, b, p = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); c = int(sys.argv[5]) if len(sys.argv) > 5 else 6; W, H = 426, 240; L = []
for i in range(a, b, p):
    f = '/tmp/lobo/ev/g_%04d.jpg' % i
    if not os.path.exists(f): continue
    im = cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_2)
    if im is None: continue
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); cv2.putText(im, '%d  %.1f' % (i, i/30), (6, 16), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA); L.append(im)
while len(L) % c: L.append(np.zeros((H, W, 3), np.uint8))
cv2.imwrite(s, np.concatenate([np.concatenate(L[i:i + c], 1) for i in range(0, len(L), c)]), [cv2.IMWRITE_JPEG_QUALITY, 86]); print(len(L))
