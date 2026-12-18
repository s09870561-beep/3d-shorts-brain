import sys, json, subprocess, concurrent.futures as cf
# usage: chan.py <handle> <n> <out.json>   -> recent n shorts of the channel with views/date/duration
h, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
def run(args, t=120):
    p = subprocess.run([sys.executable, '-m', 'yt_dlp', '--js-runtimes', 'node', '--no-warnings'] + args,
                       capture_output=True, timeout=t)
    return p.stdout
ids = [e['id'] for e in json.loads(run(['--flat-playlist', '--playlist-end', str(n), '-J',
       f'https://www.youtube.com/{h}/shorts']))['entries']]
def go(i):
    try:
        s = run(['--skip-download', '--print', '%(id)s\t%(view_count)s\t%(upload_date)s\t%(duration)s\t%(channel_follower_count)s\t%(title)s',
                 'https://www.youtube.com/shorts/' + i], 90).decode('utf8', 'replace').strip().split('\t')
        return dict(id=s[0], views=int(s[1]), date=s[2], dur=s[3], subs=s[4], title=s[5])
    except Exception as e:
        return dict(id=i, err=str(e)[:60])
with cf.ThreadPoolExecutor(4) as ex:
    res = list(ex.map(go, ids))
json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False)
ok = [r for r in res if 'views' in r]
print(h, len(ok), '/', len(res), 'subs', ok[0]['subs'] if ok else '?')
