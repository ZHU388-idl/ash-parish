"""Fetch selected Poly Haven CC0 glTF set-dressing assets at 2K, with hash verification."""
from pathlib import Path
import hashlib, json, time, urllib.request
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'world' / 'models' / 'polyhaven'
ASSETS = ('dead_tree_trunk_02', 'rock_moss_set_01', 'concrete_road_barrier', 'barrel_03', 'old_military_crate', 'old_tyre', 'dry_branches_medium_01', 'metal_jerrycan', 'wooden_ladder', 'barrel_stove', 'rusted_wheel_rim_01', 'tree_stump_01', 'tree_stump_02', 'pine_roots', 'dead_tree_trunk', 'rock_moss_set_02')
UA = 'AshParish/1.0 (independent environment art project)'

def get_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

def fetch(url, dest, expected_md5):
    if dest.is_file() and hashlib.md5(dest.read_bytes()).hexdigest() == expected_md5:
        return dest.stat().st_size
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    last = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                payload = response.read()
            actual = hashlib.md5(payload).hexdigest()
            if actual != expected_md5:
                raise ValueError(f'hash mismatch for {dest.name}: {actual}')
            tmp = dest.with_suffix(dest.suffix + '.part')
            tmp.write_bytes(payload)
            tmp.replace(dest)
            return len(payload)
        except Exception as exc:
            last = exc
            if attempt < 4:
                time.sleep(2 ** attempt)
    raise RuntimeError(f'failed to fetch {url}: {last}')

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = OUT / 'manifest.json'
    records = json.loads(manifest.read_text('utf8')) if manifest.exists() else {}
    meta = json.loads((ROOT/'assets.json').read_text('utf8'))
    from concurrent.futures import ThreadPoolExecutor, as_completed
    def acquire(asset):
        info = meta[asset]
        variants = get_json('https://api.polyhaven.com/files/'+asset)['gltf']
        size = '2k' if asset in ASSETS[:2] or asset in ('tree_stump_01','tree_stump_02','pine_roots') or '1k' not in variants else '1k'
        model = variants[size]['gltf']
        folder = OUT / asset
        name = model['url'].split('/')[-1]
        files = dict(model['include']); files[name] = model
        hashes={};total=0
        for rel,spec in files.items():
            dest=(folder/rel).resolve()
            if not dest.is_relative_to(folder.resolve()): raise ValueError(rel)
            total+=fetch(spec['url'],dest,spec['md5']); hashes[rel]=spec['md5']
        return dict(name=info['name'],authors=info.get('authors', {}),polycount=info.get('polycount'),
              dimensions_mm=info.get('dimensions'),source='https://polyhaven.com/a/'+asset,license='CC0 1.0',
              download_resolution=size+' glTF', downloaded_bytes=total,model_file=name, md5=hashes)
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs={pool.submit(acquire,k):k for k in ASSETS if k not in records or not (OUT/k/records[k]['model_file']).is_file()}
        for job in as_completed(jobs):
            k=jobs[job]
            try:
                records[k]=job.result()
                manifest.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n','utf8')
                print(k,records[k]['downloaded_bytes'],'verified',flush=True)
            except Exception as error: print(k,repr(error),flush=True)
    if set(ASSETS)-set(records): raise SystemExit('Not all assets available.')

if __name__ == '__main__':
    main()
