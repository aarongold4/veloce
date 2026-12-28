# Builds the game for the arcade site and copies it there. The arcade's host shrinks pictures over 1600 pixels, so all but the menu pictures are stored as .webp.bin.
# Usage: from source/, python3 tools/tosite.py SITE_REPO [v1].
# Copies the built game into the arcade site: python3 tosite.py SITE_REPO [v1]. Use a new version folder for every update, since files in it are stored for good.
import sys,os,shutil,re,subprocess,gzip
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'));S=sys.argv[1];V=sys.argv[2] if len(sys.argv)>2 else 'v1';D=f'{S}/site/veloce';T=f'{D}/{V}'
B='/tmp/veloce_site_build';shutil.rmtree(B,1);subprocess.run(['npx','vite','build'],cwd=f'{R}/source',env={**os.environ,'OUT':B,'BIN':'1'},check=True,stdout=subprocess.DEVNULL)
for f in os.listdir(D):
    if f not in('share.jpg',):
        p=f'{D}/{f}';shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
shutil.copytree(f'{R}/a',f'{T}/a',dirs_exist_ok=True)
for p,_,F in os.walk(f'{T}/a'):
    for f in F:
        if f.endswith('.webp') and not p.endswith('/ui'):os.rename(f'{p}/{f}',f'{p}/{f}.bin')
# Data files that shrink by an eighth or more are stored gzipped under the same name; the game looks at the first two bytes (src/load.js, grab).
saved=0
for p,_,F in os.walk(f'{T}/a'):
    for f in F:
        q=f'{p}/{f}'
        if f.endswith('.bin') and not f.endswith('.webp.bin') and os.path.getsize(q)>60000:
            d=open(q,'rb').read();z=gzip.compress(d,9,mtime=0)
            if len(z)<len(d)*.875:open(q,'wb').write(z);saved+=len(d)-len(z)
print('data files compressed by',round(saved/1e6,1),'MB')
shutil.copytree(f'{B}/js',f'{T}/js',ignore=lambda d,n:[x for x in n if x.endswith('.woff')])
for f in('LICENSE','THREE-LICENSE.txt'):shutil.copy(f'{R}/{f}',T)
shutil.copy(f'{B}/v.txt',T)
c=open(f'{R}/credits.html').read();assert './"' in c;open(f'{T}/credits.html','w').write(c.replace('href="./"','href="/veloce/"'))
shutil.copy(f'{S}/site/utsusemi/.htaccess',D)
# the meeting point for races with friends sits beside the page, outside the version folder, and its answers are never stored
shutil.copy(f'{R}/net.php',D);open(f'{D}/.htaccess','a').write('<IfModule mod_headers.c>\n<FilesMatch "\\.php$">\nHeader set Cache-Control "no-store"\n</FilesMatch>\n</IfModule>\n')
t='Veloce | Free 3D Car Racing Game, No Download';d='A free 3D racing game in your browser. Race seven supercars through Amalfi, Tel Aviv, Los Angeles and Tokyo against seven rivals, or online with friends. No download.'
h=open(f'{B}/index.html').read()
h=re.sub(r'<title>.*?</title>',f'<title>{t}</title><base href="/veloce/{V}/">',h,count=1)
h=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{d}"><link rel="canonical" href="https://cardandarcadegames.com/veloce/"><meta property="og:type" content="website"><meta property="og:title" content="Veloce"><meta property="og:description" content="{d}"><meta property="og:url" content="https://cardandarcadegames.com/veloce/"><meta property="og:image" content="https://cardandarcadegames.com/veloce/share.jpg"><meta name="twitter:card" content="summary_large_image">',h,count=1)
h=re.sub(r'<link rel="icon"[^>]*>','<link rel="icon" type="image/svg+xml" href="/favicon.svg">',h,count=1)
a='<a id="cred" href="credits.html">Credits</a>';assert a in h
h=h.replace(a,'<nav id="cred"><a href="/">All games</a><a href="credits.html">Credits</a></nav>').replace('</head>','<style>nav#cred{display:flex;gap:22px;top:21px}nav#cred a{color:inherit;display:inline-flex;align-items:center;min-height:44px}nav#cred a:first-child{color:#fff}@media (max-width:1180px){nav#cred{gap:14px}}</style></head>',1)
open(f'{D}/index.html','w').write(h)
n=sum(os.path.getsize(os.path.join(p,f)) for p,_,F in os.walk(D) for f in F);print('site/veloce',round(n/1e6),'MB')
