import asyncio,io,re,glob,html,os,json
from playwright.async_api import async_playwright
from PIL import Image
SITE='/home/claude/meatandpotatoes/site'; F='file:///home/claude/build/fonts/node_modules/@fontsource'
rd=lambda f: io.open(os.path.join(SITE,f),encoding='utf-8').read()
def wr(f,s): io.open(os.path.join(SITE,f),'w',encoding='utf-8').write(s)
cb=rd('cookbook.html'); CAT=dict(re.findall(r'<a href="([^"]+)" class="hv-1 cb-card" data-cat="([^"]*)"',cb))
LABEL={'who.html':'About us','work-with-us.html':'Services','how.html':'Tools and prompts','assertion-lens.html':'Free prompt','aria-assessment.html':'Free tool','cookbook.html':'The cookbook','the-short-version.html':'The short version','faq.html':'Questions','what.html':'The basics','whats-inside.html':'The basics','why.html':'The basics','where.html':'The basics','ai-terms.html':'AI terms'}
SKIP={'index.html','could-ai-kill-you.html'}
TPL='''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fraunces;font-weight:600;src:url(%(F)s/fraunces/files/fraunces-latin-600-normal.woff2)}
@font-face{font-family:Fraunces;font-weight:500;src:url(%(F)s/fraunces/files/fraunces-latin-500-normal.woff2)}
@font-face{font-family:HG;font-weight:500;src:url(%(F)s/hanken-grotesk/files/hanken-grotesk-latin-500-normal.woff2)}
@font-face{font-family:HG;font-weight:700;src:url(%(F)s/hanken-grotesk/files/hanken-grotesk-latin-700-normal.woff2)}
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;background:#ece4d4;color:#1c1813;font-family:HG,sans-serif;overflow:hidden}
.f{position:absolute;inset:0;border:14px solid #1c1813;padding:46px 62px 44px 78px;display:flex;flex-direction:column}
.bar{position:absolute;left:14px;top:14px;bottom:14px;width:22px;background:#b0463a}
.logo{font-family:Fraunces;font-weight:600;font-size:27px;letter-spacing:.01em}.logo b{color:#b0463a;font-weight:600}
.tag{font-weight:700;font-size:13px;letter-spacing:.24em;color:#b0463a;margin-top:3px}
.mid{flex:1;display:flex;flex-direction:column;justify-content:center;min-height:0}
.lab{font-weight:700;font-size:19px;letter-spacing:.2em;text-transform:uppercase;color:#b0463a;margin-bottom:18px}
h1{font-family:Fraunces;font-weight:600;line-height:1.06;letter-spacing:-.022em;text-wrap:balance}
.ft{display:flex;justify-content:space-between;align-items:baseline;font-size:22px;font-weight:500;color:#4a4034;border-top:2px solid #1c1813;padding-top:18px}
.ft b{font-family:Fraunces;font-weight:600;color:#1c1813}
</style></head><body><div class="f"><div class="bar"></div><div><div class="logo">MEAT <b>&amp;</b> POTATOES</div><div class="tag">PLAIN-SPOKEN AI</div></div>
<div class="mid"><div class="lab">%(lab)s</div><h1 id="h" style="font-size:%(fs)spx">%(h)s</h1></div>
<div class="ft"><span>%(by)s</span><b>meatandpotatoes.ai</b></div></div></body></html>'''
async def main():
    os.makedirs(SITE+'/assets/og',exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1200,'height':630}); n=0
        for path in sorted(glob.glob(SITE+'/*.html')):
            f=os.path.basename(path)
            if f in SKIP: continue
            s=rd(f); h=re.search(r'<h1[^>]*>(.*?)</h1>',s,re.S); h=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',h.group(1)))).strip()
            art=f in CAT; term='AI terms</a> &middot;' in s
            lab=CAT[f] if art else ('AI terms' if term else LABEL.get(f,'Meat & Potatoes'))
            by='Nayan Mohapatra &amp; Mike Butler' if (art or term) else 'Plain-English writing on AI'
            L=len(h); fs=96 if L<=28 else 82 if L<=45 else 68 if L<=70 else 58 if L<=95 else 48
            while True:
                open('/tmp/og.html','w',encoding='utf-8').write(TPL%dict(F=F,lab=html.escape(lab),h=html.escape(h),fs=fs,by=by))
                await pg.goto('file:///tmp/og.html'); await pg.evaluate('document.fonts.ready')
                hh=await pg.evaluate("document.getElementById('h').getBoundingClientRect().height")
                if hh<=330 or fs<=36: break
                fs-=4
            slug=f[:-5]; await pg.screenshot(path='/tmp/og.png')
            Image.open('/tmp/og.png').convert('RGB').save(f'{SITE}/assets/og/{slug}.jpg','JPEG',quality=86,optimize=True)
            new=f'https://meatandpotatoes.ai/assets/og/{slug}.jpg'
            s2=re.sub(r'(<meta property="og:image" content=")[^"]*(")',lambda m: m.group(1)+new+m.group(2),s,count=1)
            s2=s2.replace('"image": "https://meatandpotatoes.ai/assets/og-default.jpg"','"image": "'+new+'"')
            if s2!=s: wr(f,s2)
            n+=1
        await b.close(); print('images',n)
asyncio.run(main())
