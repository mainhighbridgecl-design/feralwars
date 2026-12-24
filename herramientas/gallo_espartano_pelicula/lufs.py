import sys, subprocess, re, glob, os
for f in sorted(glob.glob(sys.argv[1] + '/*.wav')):
    n = os.path.basename(f)[:-4]
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-stream_loop', '3' if os.path.getsize(f) < 300000 else '0', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]; M = max(float(x) for x in re.findall(r'M:\s*(-?[\d.]+)', r)); print(f'{n:16s} I {I:>6}  M max {M:6.1f}')
