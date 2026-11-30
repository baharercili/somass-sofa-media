from pathlib import Path,PurePosixPath
import hashlib,io,json,os,zipfile
p=Path(__file__).resolve().parent;m=json.loads((p/'manifest.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest();raw=b''
for r in m['parts']:
 b=(p/r['name']).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'];raw+=b
assert len(raw)==m['archiveBytes']and sha(raw)==m['archiveSHA256'];out=Path('_site');out.mkdir(exist_ok=True)
assert sum(f.stat().st_size for f in out.rglob('*')if f.is_file())==m.get('previousSiteBytes',0)
for n,h in m.get('protectedFiles',{}).items():assert sha((out/n).read_bytes())==h,n
with zipfile.ZipFile(io.BytesIO(raw))as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(m['members'])and set(z.namelist())=={r['path']for r in m['members']}
 for r in m['members']:
  n=r['path'];q=PurePosixPath(n);assert not q.is_absolute()and '..'not in q.parts and q.as_posix()==n and '\\'not in n;assert n.startswith('sofa-commercial-v205-1287f88054ae/')and Path(n).suffix in ['.avif','.json'];b=z.read(n);assert len(b)==r['bytes']and sha(b)==r['sha256'];d=out/Path(*q.parts);d.parent.mkdir(parents=True,exist_ok=True);t=d.with_name(d.name+'.tmp');t.write_bytes(b);os.replace(t,d)
assert sum(f.stat().st_size for f in out.rglob('*')if f.is_file())==m['actualSiteBytes']<1000000000
for n,h in m.get('protectedFiles',{}).items():assert sha((out/n).read_bytes())==h,n
print(json.dumps({'pass':True,'images':m['actualImageCount'],'completeVariants':m['newCompleteVariants'],'actualSiteBytes':m['actualSiteBytes']}))
