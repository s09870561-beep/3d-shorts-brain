"""python snowsniper/scripts/assemble.py FRAMES_DIR OUT.mp4 AUDIO.wav [--up 2] [--crf 15]   (run from the project root)
Writes OUT (captions + stat pops) and OUT_nocaps (stat pops only).
Captions = the sniper release spec: one Title Case word at a time, Montserrat ExtraBold 104, white, 5 px dark outline,
soft blurred shadow copy +4/+8 px, centre (540, 1330) of 1920. Numbers in coral at 116. Stat pops in bold yellow
at 19 % height (inside the safe zone: top 15 % stays clear) with a 160 -> 100 % scale pop.
--up N upscales small preview frames before the text is burnt in (so it stays legible)."""
import sys, json, subprocess, os, math
import cv2

a = sys.argv[1:]
D, out, AUD = a[:3]
UP = int(a[a.index('--up') + 1]) if '--up' in a else 1
CRF = a[a.index('--crf') + 1] if '--crf' in a else '15'
R = 'snowsniper/'
N = 1053
FONTS = 'assets/fonts/montserrat'
FIX = {'40.': 'Forty', 'haiha,': 'Häyhä,', 'haiha': 'Häyhä'}
HI = {'100'}                                       # numbers in coral (Forty stays white: the stat pop carries -40)
GOLD = {78, 123, 176, 246, 360, 433, 506, 629, 853}  # gold keywords by first frame: enemy, cloud, snow, blasts, freezes, flashes, iron, hunting, jaw
DROP = {744}                                       # '500': the counter carries it (two numbers on screen)
words = json.load(open(R + 'snowsniper_timestamps.json', encoding='utf8'))['words']


def tc(t):
    t = FIX.get(t.lower(), t).strip('.,?!')
    return '-'.join(p[:1].upper() + p[1:] for p in t.split('-'))


ev = [[x['f'], max(x['f'] + 4, round(x['e'] * 30)), tc(x['w']), 'hi' if x['w'].strip('.,?!°').lower() in HI else ('gold' if x['f'] in GOLD else '')]
      for x in words if x['f'] not in DROP]
ev[0][0] = 1
for e0, e1 in zip(ev, ev[1:]):                      # hold each word until the next one if the gap is short
    e0[1] = e1[0] if e1[0] - e0[1] <= 14 else e0[1] + 6
for i in range(len(ev) - 1):                        # >= 4 f per caption: push the next word's start if needed
    if ev[i][1] - ev[i][0] < 4:
        ev[i][1] = ev[i][0] + 4
        ev[i + 1][0] = max(ev[i + 1][0], ev[i][1])
ev[-1][1] = min(N + 1, ev[-1][1] + 8)

H0, W0 = cv2.imread(os.path.join(D, 'f0001.png')).shape[:2]
W, H = W0 * UP, H0 * UP
s = H / 1920


def ts(f):
    t = max(0.0, (f - 1) / 30.0)
    return '%d:%02d:%05.2f' % (int(t // 3600), int(t // 60 % 60), t % 60)


YEL = '&H0020D4FF'
L = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', 'WrapStyle: 2', 'ScaledBorderAndShadow: yes',
     'YCbCr Matrix: TV.709', '', '[V4+ Styles]',
     'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, '
     'StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
     f'Style: Cap,Montserrat ExtraBold,{100 * s:.0f},&H00FFFFFF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,{5 * s:.1f},0,5,20,20,0,1',
     f'Style: Sh,Montserrat ExtraBold,{100 * s:.0f},&H70000000,&H70000000,&H70000000,&H00000000,0,0,0,0,100,100,0,0,1,{9 * s:.1f},0,5,20,20,0,1',
     f'Style: T,Montserrat ExtraBold,{150 * s:.0f},{YEL},&H00FFFFFF,&H00181818,&H70000000,0,0,0,0,100,100,0,0,1,{9 * s:.1f},{3 * s:.1f},5,0,0,0,1',
     f'Style: L,Montserrat ExtraBold,{58 * s:.0f},&H00F4F4F4,&H00FFFFFF,&H00181818,&H70000000,0,0,0,0,100,100,0,0,1,{5 * s:.1f},{2 * s:.1f},5,0,0,0,1',
     '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
POP = '\\fscx160\\fscy160\\t(0,170,\\fscx100\\fscy100)'
Y1, Y2 = 0.19, 0.265


def stat(f0, f1, text, style='T', y=Y1, size=None, pop=True):
    fs = f'\\fs{size * s:.0f}' if size else ''
    return f'Dialogue: 2,{ts(f0)},{ts(f1)},{style},,0,0,0,,{{\\an5\\pos({W / 2:.0f},{H * y:.0f}){fs}{POP if pop else ""}\\fad(0,120)}}{text}'


T = [stat(2, 62, '−40 °C', size=170),
     stat(700, 729, 'UNDER 100 DAYS', size=110),
     stat(913, 938, '13 MARCH 1940', size=118),
     stat(952, 989, 'SIMO HÄYHÄ', size=132),
     stat(956, 989, '1905–2002', 'L', Y2, size=84, pop=False),
     stat(993, 1047, 'THE WHITE DEATH', size=88)]
# "over 500 hits": the counter runs up to 500 on the spoken number, then "500+" holds; place label underneath
cnt = [(730 + round(k * 18 / 14), n) for k, n in enumerate((20, 60, 110, 170, 230, 290, 340, 385, 420, 450, 470, 485, 494, 498, 500))]
for k, (f0, n) in enumerate(cnt):
    f1 = cnt[k + 1][0] if k < len(cnt) - 1 else 752
    T.append(f'Dialogue: 2,{ts(f0)},{ts(f1)},T,,0,0,0,,{{\\an5\\pos({W / 2:.0f},{H * Y1:.0f})\\fs{160 * s:.0f}}}{n}')
T.append(stat(752, 792, '500+', size=160))
T.append(stat(760, 792, 'KOLLAA, FINLAND · 1939–40', 'L', Y2, size=84, pop=False))
C = []
for f0, f1, t, hi in ev:
    fs, col = {'hi': (116, '&H6874FF&'), 'gold': (116, '&H2EC9FF&')}.get(hi, (104, '&HFFFFFF&'))
    C += [f'Dialogue: 4,{ts(f0)},{ts(f1)},Sh,,0,0,0,,{{\\an5\\blur10\\pos({544 * s:.0f},{1338 * s:.0f})\\fs{fs * s:.0f}}}{t}',
          f'Dialogue: 5,{ts(f0)},{ts(f1)},Cap,,0,0,0,,{{\\an5\\pos({540 * s:.0f},{1330 * s:.0f})\\fs{fs * s:.0f}\\1c{col}}}{t}']
os.makedirs('_temp', exist_ok=True)
open('_temp/ss_caps.ass', 'w', encoding='utf8').write('\n'.join(L + T + C))
open('_temp/ss_stats.ass', 'w', encoding='utf8').write('\n'.join(L + T))
enc = ['-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-x264-params', 'aq-mode=3', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
       '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{N / 30:.6f}']
up = f'scale={W}:{H}:flags=lanczos,' if UP > 1 else ''
for o, ass in ((out[:-4] + '_nocaps.mp4', 'ss_stats'), (out, 'ss_caps')):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-start_number', '1', '-i', f'{D}/f%04d.png',
                    '-i', AUD, '-map', '0:v', '-map', '1:a',
                    '-vf', f'{up}subtitles=_temp/{ass}.ass:fontsdir={FONTS},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
                    '-crf', CRF, '-maxrate', '40M', '-bufsize', '80M', *enc, o], check=True)
    print('done', o, os.path.getsize(o) // 1024, 'KB')
print('words', len(ev), 'shortest caption', min(e1 - e0 for e0, e1, _, _ in ev))
