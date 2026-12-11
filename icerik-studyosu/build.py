"""Publish only explicitly listed, hash-checked assets to a separate Pages directory."""
from pathlib import Path
import os, tempfile, urllib.request, json, zipfile, hashlib, shutil, re, sys
here=Path(__file__).resolve().parent
dest=Path(sys.argv[1])/'icerik-studyosu'
dest.mkdir(parents=True,exist_ok=True)
def check_file(p,checksum):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    if h.hexdigest()!=checksum: raise ValueError('Unexpected file contents: '+str(p))
def basename(s):
    if not re.fullmatch('[a-zA-Z0-9_.-]+',s) or '..' in s: raise ValueError(s)
    return s
catalogue=json.loads((here/'approved.json').read_text())
seen=set()
for i,series in enumerate(catalogue):
    assert series['items']
    with tempfile.TemporaryDirectory() as temp:
        bundle=Path(temp)/'pack.zip'
        if os.environ.get('STUDIO_LOCAL_ZIP') and i==0:
            bundle=Path(os.environ['STUDIO_LOCAL_ZIP'])
        else:
            assert series['archive'].startswith('https://github.com/baharercili/')
            from subprocess import run
            run(['curl','--proto','=https','-fLsS','--max-time','300','--retry','3','-o',str(bundle),series['archive']],check=True)
        check_file(bundle,series['digest'])
        with zipfile.ZipFile(bundle) as archive:
            for item in series['items']:
                uid=basename(item['id'])
                if uid in seen: raise ValueError(uid)
                seen.add(uid)
                filename=basename(item['source'])
                if not filename.lower().endswith(('.mp4','.png','.webp','.jpg','.jpeg')):raise ValueError(filename)
                target=dest/filename
                if target.exists():raise ValueError('duplicate '+filename)
                with archive.open(filename) as src, target.open('wb') as out:
                    shutil.copyfileobj(src,out)
                check_file(target,item['sha256'])
                poster=basename(item['poster'])
                shutil.copyfile(here/'approved'/poster,dest/poster)
                del item['sha256']
template=(here/'index.html').read_text()
assert template.count('/*CATALOGUE*/[]')==1
data=json.dumps(catalogue,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
(dest/'index.html').write_text(template.replace('/*CATALOGUE*/[]',data))
print('Studio:',len(seen),'verified assets,',sum(p.stat().st_size for p in dest.iterdir()),'bytes')
