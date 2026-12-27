import base64,glob,io,json,subprocess,sys,time
from PIL import Image
from playwright.sync_api import sync_playwright
sv=subprocess.Popen([sys.executable,'-m','http.server','8123'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL);time.sleep(1)
exe=(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob('/root/.cache/ms-playwright/chromium*/chrome-linux*/chrome'))[0]
im=lambda u:Image.open(io.BytesIO(base64.b64decode(u.split(',')[1])))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path=exe,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.on('console',lambda m:print(m.text[:200]) if m.type=='error' else 0);g.on('pageerror',lambda e:print(e))
    g.goto('http://localhost:8123/cena.html');g.wait_for_function('window.ok',timeout=60000)
    s=g.evaluate('sprites()');im(s['png']).save('pistoleiro.webp',quality=82,alpha_quality=90,method=6);json.dump({'muz':s['muz'],'n':s['n']},open('mira.json','w'));print(s['n'],s['muz'])
    for n,d in(('dark',True),('light',False)): im(g.evaluate(f'fundo({str(d).lower()})')).convert('RGB').save(f'deserto-{n}.webp',quality=74,method=6)
finally: sv.kill()
a=Image.open('pistoleiro.webp').convert('RGBA');c=Image.new('RGB',(1920,a.height+2*612),'#7788aa');c.paste(a,(0,0),a)
for i,n in enumerate(('dark','light')): c.paste(Image.open(f'deserto-{n}.webp'),(0,a.height+i*612))
c.save('ver.png')
