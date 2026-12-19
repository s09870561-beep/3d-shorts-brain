"""python fill_evens.py DIR N : every missing fNNNN.png is a copy of the nearest earlier frame (15 fps preview)."""
import sys, os, shutil
D, N = sys.argv[1], int(sys.argv[2])
last = None
n = 0
for f in range(1, N + 1):
    p = os.path.join(D, 'f%04d.png' % f)
    if os.path.exists(p):
        last = p
    elif last:
        shutil.copyfile(last, p); n += 1
print('filled', n)
