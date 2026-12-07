#!/usr/bin/env python3
"""Rebuild site/feed.xml from the article cards in site/cookbook.html.
Run from the repo root after adding an article:  python3 tools/build_feed.py"""
import io, re, html, json, os, datetime, email.utils
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
BASE = 'https://meatandpotatoes.ai/'
MON = {m: i + 1 for i, m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split())}
def text(x): return html.unescape(re.sub(r'<[^>]+>', '', x)).strip()
c = io.open(os.path.join(SITE, 'cookbook.html'), encoding='utf-8').read()
cards = re.findall(r'<a href="([^"]+)" class="hv-1 cb-card" data-cat="([^"]*)" data-col="([^"]*)".*?<h2[^>]*>(.*?)</h2>\s*<p[^>]*>(.*?)</p>.*?padding-top:24px[^>]*>(.*?)</div>', c, re.S)
items = []
for href, cat, col, h, p, meta in cards:
    page = io.open(os.path.join(SITE, href), encoding='utf-8').read()
    m = re.search(r'"datePublished":\s*"(\d{4})-(\d{2})-(\d{2})', page)
    if m: d = datetime.datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), 12, tzinfo=datetime.timezone.utc)
    else:
        mm = re.match(r'([A-Z]{3}) (\d{4})', text(meta)); d = datetime.datetime(int(mm.group(2)), MON[mm.group(1)], 1, 12, tzinfo=datetime.timezone.utc)
    url = BASE + href[:-5]
    items.append((d, '<item><title>%s</title><link>%s</link><guid isPermaLink="true">%s</guid><pubDate>%s</pubDate><category>%s</category><dc:creator>Nayan Mohapatra and Mike Butler</dc:creator><description>%s</description></item>' % (
        html.escape(text(h)), url, url, email.utils.format_datetime(d), html.escape(cat), html.escape(text(p)))))
items.sort(key=lambda x: x[0], reverse=True)
out = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">\n<channel>\n'
       '<title>Meat &amp; Potatoes: plain-spoken AI</title>\n<link>%s</link>\n<atom:link href="%sfeed.xml" rel="self" type="application/rss+xml"/>\n'
       '<description>Plain-English writing on AI for the people who have to make decisions about it.</description>\n<language>en</language>\n<lastBuildDate>%s</lastBuildDate>\n%s\n</channel>\n</rss>\n') % (
       BASE, BASE, email.utils.format_datetime(items[0][0]), '\n'.join(i[1] for i in items))
io.open(os.path.join(SITE, 'feed.xml'), 'w', encoding='utf-8').write(out)
print('feed.xml:', len(items), 'items, newest', items[0][0].date())
