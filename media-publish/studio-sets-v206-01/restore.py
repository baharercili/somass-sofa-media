from pathlib import Path,PurePosixPath
import hashlib,io,json,os,zipfile
p=Path(__file__).resolve().parent;m=json.loads((p/'manifest.json').read_bytes());sha=lambda b:hashlib.sha256(b).hexdigest();out=Path('_site');raw=b''
def verify(records):
 for n,r in records.items():
  q=out/n;assert q.is_file()and not q.is_symlink(),n;b=q.read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'],n
assert m['publicationAuthorized']and m['newImageCount']==12
assert sum(f.stat().st_size for f in out.rglob('*')if f.is_file())==m['previousSiteBytes']
assert {f.relative_to(out).as_posix()for f in out.rglob('*')if f.is_file()}==set(m['protectedFiles'])
verify(m['protectedFiles']);assert len(list(out.rglob('*.avif')))==1000
for r in m['parts']:
 b=(p/r['name']).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'];raw+=b
assert len(raw)==m['archiveBytes']and sha(raw)==m['archiveSHA256']
with zipfile.ZipFile(io.BytesIO(raw))as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(m['members'])==12 and set(z.namelist())=={r['path']for r in m['members']}
 for r in m['members']:
  n=r['path'];q=PurePosixPath(n);assert n and not q.is_absolute()and '..'not in q.parts and '.git'not in q.parts and q.as_posix()==n and "\\"not in n
  assert n.startswith(m['exactPrefix']+'/photos/')and Path(n).suffix=='.avif';b=z.read(n);assert len(b)==r['bytes']and sha(b)==r['sha256'];d=out/Path(*q.parts);assert not d.exists();d.parent.mkdir(parents=True,exist_ok=True);t=d.with_name(d.name+'.v206-tmp');t.write_bytes(b);os.replace(t,d)
verify(m['protectedFiles']);verify({r['path']:r for r in m['members']})
assert len(list(out.rglob('*.avif')))==1012 and sum(f.stat().st_size for f in out.rglob('*')if f.is_file())==m['actualSiteBytes']<1000000000
print(json.dumps({'pass':True,'revision':m['revision'],'oldAVIFsPreserved':1000,'newAVIFs':12,'newMediaBytes':m['newMediaBytes'],'actualSiteBytes':m['actualSiteBytes'],'allProtectedFilesExact':True}))
