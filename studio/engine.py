from urllib.request import Request,urlopen
import pathlib, concurrent.futures as cf,time, re,hashlib,zipfile
url='https://downloads.godotengine.org/?version=4.5.1&flavor=stable&slug=win64.exe.zip&platform=windows.64'
p=pathlib.Path('cache')
def getpart(s,e):
 target=p/f'gd-{s}.part'
 if target.exists() and target.stat().st_size==e-s+1:return target
 for n in range(6):
  try:
   with urlopen(Request(url,headers={'User-Agent':'curl/8.13.0','Range':'bytes=%d-%d'%(s,e)}),timeout=40) as f:
    cr=f.getheader('Content-Range');print(cr,flush=True)
    assert cr.startswith(f'bytes {s}-')
    b=f.read();assert len(b)==e-s+1;target.write_bytes(b);return target
  except Exception as ex:print(ex,flush=True);time.sleep(n+1)
 raise Exception('incomplete')
with urlopen(Request(url,headers={'User-Agent':'curl/8.13.0','Range':'bytes=0-10'}),timeout=50) as f:
 print(f.status, f.url[:105],f.getheader('Content-Range'),flush=True);size=int(f.getheader('Content-Range').split('/')[-1]);url=f.url
start=min(44000000,pathlib.Path('godot.zip').stat().st_size);stride=3800000
with cf.ThreadPoolExecutor(5) as pool:
 fs=[pool.submit(getpart,s,min(s+stride,size)-1) for s in range(start,size,stride)]
 with open('cache/engine.zip','wb') as out:
  out.write(open('godot.zip','rb').read(start))
  for task in fs:out.write(task.result().read_bytes())
print(hashlib.sha512(open('cache/engine.zip','rb').read()).hexdigest(),flush=True)
with zipfile.ZipFile('cache/engine.zip') as z:print(z.namelist(),z.testzip())

