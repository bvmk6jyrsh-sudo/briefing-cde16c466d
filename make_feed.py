# Génère feed.xml à partir des MP3 dans episodes/ (nommés AAAA-MM-JJ.mp3)
import os, sys, glob, subprocess, datetime, html
BASE = sys.argv[1].rstrip('/')  # ex: https://user.github.io/briefing-xxx
root = os.path.dirname(os.path.abspath(sys.argv[2] if len(sys.argv)>2 else __file__))
JOURS=['lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche']
MOIS=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
items=[]
for f in sorted(glob.glob(os.path.join(root,'episodes','*.mp3')), reverse=True)[:60]:
    day=os.path.basename(f)[:-4]; d=datetime.date.fromisoformat(day)
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip())
    title=f"Morning Briefing – {d.strftime('%A')}, {d.strftime('%B')} {d.day}"
    txt=os.path.join(root,'episodes',day+'.txt'); desc=open(txt).read() if os.path.exists(txt) else title
    pub=datetime.datetime(d.year,d.month,d.day,3,0,tzinfo=datetime.timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')
    # GUID stable (sans la taille) a partir du 7/12 ; anciens episodes inchanges pour eviter les doublons
    gid=f'briefing-{day}-{os.path.getsize(f)}' if day<='2026-12-06' else f'briefing-{day}'
    items.append(f"""<item><title>{html.escape(title)}</title><description>{html.escape(desc)}</description>
<enclosure url="{BASE}/episodes/{day}.mp3" length="{os.path.getsize(f)}" type="audio/mpeg"/>
<guid isPermaLink="false">{gid}</guid><pubDate>{pub}</pubDate><itunes:duration>{int(dur)}</itunes:duration></item>""")
NOW=datetime.datetime.now(datetime.timezone.utc).strftime('%a, %d %b %Y %H:%M:%S +0000')
feed=f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
<channel><title>Andrea's Morning Briefing</title><link>{BASE}/</link><language>en</language><atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/><ttl>15</ttl><lastBuildDate>{NOW}</lastBuildDate><itunes:type>episodic</itunes:type>
<description>Your audio briefing every morning: world news, economics, Wall Street, markets and culture.</description>
<itunes:author>Claude</itunes:author><itunes:explicit>false</itunes:explicit><itunes:block>Yes</itunes:block>
<itunes:image href="{BASE}/cover-en2.jpg"/><itunes:category text="News"/>
{''.join(items)}
</channel></rss>"""
open(os.path.join(root,'feed.xml'),'w').write(feed); print('items',len(items))
