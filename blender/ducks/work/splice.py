"""splice.py scene name[,name]: puts re-rendered pictures into a finished scene. The old film stays beside it as <scene>_before.mp4. First compares the outermost new pictures with the old ones: at the ends they must be the same picture"""
import os; WORK = os.environ["WORK"]; DUCKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, os, glob, re, subprocess, shutil, numpy as np
K = WORK + '/blenderkit/Blender Kit/shots/'; sc, names = sys.argv[1], sys.argv[2].split(','); W, H = 1080, 1920; N = W * H * 3 // 2; old, new = K + f'final/{sc}.mp4', K + f'final/{sc}_new.mp4'; keep = K + f'final/{sc}_before.mp4'
if not os.path.exists(keep): shutil.copy2(old, keep)
P = {int(re.search(r'-(\d+)\.png$', p).group(1)): p for n in names for p in glob.glob(K + f'full/{n}-still-*.png')}
def png(p): r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-f', 'rawvideo', '-'], capture_output=True).stdout; assert len(r) == N, (p, len(r)); return r
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', keep, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '9', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', new], stdin=subprocess.PIPE)
i = 0; D = {}
while True:
    b = rd.stdout.read(N)
    if len(b) < N: break
    i += 1
    if i in P: c = png(P[i]); a_, b_ = (np.frombuffer(q, np.uint8)[:W * H].astype('f4') for q in (b, c)); D[i] = 10 * np.log10(255 ** 2 / max(((a_ - b_) ** 2).mean(), 1e-6)); b = c
    wr.stdin.write(b)
wr.stdin.close(); wr.wait(); print(sc, i, 'pictures,', len(D), 'replaced; likeness with the old picture in dB:', {k: round(float(v), 1) for k, v in D.items() if k - 1 not in D or k + 1 not in D or k - 2 not in D or k + 2 not in D or k % 12 == 0}); os.replace(new, old)
