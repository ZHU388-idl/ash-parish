"""Package and verify an offline Windows build without imports, test logs or local caches."""
from pathlib import Path
import zipfile,hashlib,json
root=Path(__file__).resolve().parents[1]
out=root/'cache'/'publish-09';out.mkdir(exist_ok=True,parents=True)
files=[p for p in (root/'world').rglob('*') if p.is_file() and not {'.godot','__pycache__'}.intersection(p.parts) and not p.name.endswith('.building')]
files+=list((root/'tools').glob('Godot_v4.5.1-stable_win64*.exe'))
files+=[root/s for s in ('启动灰潮镇.bat','docs/GODOT-LICENSE.txt','assets.json','docs/PLAY.txt','checks/plan.png')]
assert json.loads((root/'world/geometry/survey.json').read_text('utf8'))['occlusion_baked']
assert (root/'tools/Godot_v4.5.1-stable_win64_console.exe').exists() and (root/'tools/Godot_v4.5.1-stable_win64.exe').exists()
archive=out/'Ash-Parish-v09-Windows-x64.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for p in sorted(files):
        name=p.relative_to(root).as_posix()
        z.write(p,'Ash-Parish/'+name,compress_type=zipfile.ZIP_STORED if p.suffix in ('.jpg','.png') else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(files)
    for p in files:
        with z.open('Ash-Parish/'+p.relative_to(root).as_posix()) as f, p.open('rb') as src:
            assert hashlib.file_digest(f,'sha256').digest()==hashlib.file_digest(src,'sha256').digest(),p.name
    print('ZIP verified',len(files),'files',archive.stat().st_size,'bytes')
    test=root/'cache'/'release-smoke-09'
    if not test.exists():z.extractall(test)
print('Windows SHA256',hashlib.sha256(archive.read_bytes()).hexdigest())
