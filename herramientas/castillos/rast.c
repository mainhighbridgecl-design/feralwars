// Rasterizador simple con z-buffer. Más profundidad = más cerca de la cámara.
// Para cada píxel guarda el triángulo visible y la posición de mundo interpolada.
#include <math.h>

void rasterizar(int T, const float *sx, const float *sy, const float *sz,
                const float *wp, int W, int H, float *zbuf, int *tid, float *pos)
{
    for (int t = 0; t < T; t++) {
        float x0 = sx[3*t], x1 = sx[3*t+1], x2 = sx[3*t+2];
        float y0 = sy[3*t], y1 = sy[3*t+1], y2 = sy[3*t+2];
        float z0 = sz[3*t], z1 = sz[3*t+1], z2 = sz[3*t+2];
        float area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
        if (fabsf(area) < 1e-9f) continue;
        float minx = fminf(x0, fminf(x1, x2)), maxx = fmaxf(x0, fmaxf(x1, x2));
        float miny = fminf(y0, fminf(y1, y2)), maxy = fmaxf(y0, fmaxf(y1, y2));
        int ix0 = (int)floorf(minx), ix1 = (int)ceilf(maxx);
        int iy0 = (int)floorf(miny), iy1 = (int)ceilf(maxy);
        if (ix0 < 0) ix0 = 0; if (iy0 < 0) iy0 = 0;
        if (ix1 > W - 1) ix1 = W - 1; if (iy1 > H - 1) iy1 = H - 1;
        float inv = 1.0f / area;
        const float *p0 = wp + 9*t, *p1 = p0 + 3, *p2 = p0 + 6;
        for (int y = iy0; y <= iy1; y++) {
            float py = y + 0.5f;
            for (int x = ix0; x <= ix1; x++) {
                float px = x + 0.5f;
                float w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) * inv;
                float w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) * inv;
                float w2 = 1.0f - w0 - w1;
                const float e = -1e-5f;
                if (w0 < e || w1 < e || w2 < e) continue;
                float z = w0 * z0 + w1 * z1 + w2 * z2;
                long k = (long)y * W + x;
                if (z > zbuf[k]) {
                    zbuf[k] = z;
                    tid[k] = t;
                    if (pos) {
                        pos[3*k]   = w0*p0[0] + w1*p1[0] + w2*p2[0];
                        pos[3*k+1] = w0*p0[1] + w1*p1[1] + w2*p2[1];
                        pos[3*k+2] = w0*p0[2] + w1*p1[2] + w2*p2[2];
                    }
                }
            }
        }
    }
}
