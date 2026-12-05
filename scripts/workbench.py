#!/usr/bin/env python3
"""Validate a reviewed knowledge model and build a static, dependency-free site."""
import argparse, copy, hashlib, html, json, re, shutil, sys, urllib.request
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
ID=re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$')
def canonical(d): return json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(d): return hashlib.sha256(canonical(d).encode()).hexdigest()
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def public_source(s): return {k:s[k] for k in ('id','title','locator','publish') if k in s}
def revision(d): return digest({k:v for k,v in d.items() if k not in ('changes','expected')})
def records(d): return [r for m in d.get('modules',[]) for r in m.get('records',[])]
def validate(d):
 e=[]
 def require(ok,msg):
  if not ok:e.append(msg)
 if not isinstance(d,dict): return ['input must be an object']
 require(d.get('schemaVersion')==1,'schemaVersion must be 1')
 p=d.get('project',{})
 require(isinstance(p,dict),'project must be object')
 if not isinstance(p,dict):return e
 for k in ('name','description','repo'):require(isinstance(p.get(k),str) and bool(p[k].strip()),'project.'+k+' required')
 require(bool(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',p.get('repo',''))),'invalid owner/repo')
 require(p.get('template','ops-sop') in ('ops-sop','jiyu'),'unknown template')
 require(p.get('layout','cards') in ('cards','list'),'unknown layout')
 v=p.get('visual',{})
 require(isinstance(v,dict),'visual must be object')
 if isinstance(v,dict):
  require(v.get('font','sans') in ('sans','serif'),'unknown font')
  require(v.get('density','comfortable') in ('comfortable','compact'),'unknown density')
  require(bool(re.fullmatch(r'#[0-9a-fA-F]{6}',v.get('accent','#C83214'))),'accent must be #RRGGBB')
 for item in p.get('downloads',[]):
  require(isinstance(item,dict) and bool(item.get('title')) and bool(re.fullmatch(r'assets/[A-Za-z0-9_./-]+',item.get('path',''))) and '..' not in item.get('path',''),'download must have title and safe assets path')
 for k in ('pagesUrl',):
  if p.get(k):require(bool(re.fullmatch(r'https://[^\s<>"\']+',p[k])),'pagesUrl must be https')
 if p.get('logo'): require(bool(re.fullmatch(r'assets/[A-Za-z0-9_./-]+',p['logo'])) and '..' not in p['logo'],'logo must be safe assets path')
 sources=d.get('sources',[]); mods=d.get('modules',[]); units=d.get('sourceUnits',[])
 require(isinstance(sources,list) and bool(sources),'sources required')
 require(isinstance(mods,list) and bool(mods),'modules required')
 require(isinstance(units,list) and bool(units),'sourceUnits required')
 if not all(isinstance(x,list) for x in (sources,mods,units)):return e
 seen=set(); sids=set(); targets=set()
 for s in sources:
  if not isinstance(s,dict):e.append('invalid source');continue
  sid=s.get('id','');require(bool(ID.fullmatch(sid)) and sid not in sids,'invalid/duplicate source ID');sids.add(sid)
  require(bool(s.get('title')) and s.get('publish') is True,'source must be reviewed and publish=true: '+sid)
  if s.get('locator'):require(bool(re.fullmatch(r'https://[^\s<>"\']+',s['locator'])),'source locator must be approved public https URL')
 for m in mods:
  if not isinstance(m,dict):e.append('invalid module');continue
  mid=m.get('id','');require(bool(ID.fullmatch(mid)) and mid not in seen,'invalid/duplicate ID: '+mid);seen.add(mid);targets.add(mid)
  for k in ('title','summary'):require(isinstance(m.get(k),str) and bool(m[k].strip()),mid+': '+k+' required')
  require(isinstance(m.get('body',''),str),mid+': body must be text')
  rr=m.get('records',[]); require(isinstance(rr,list),mid+': records must be list')
  refs=m.get('sourceRefs',[]);require(isinstance(refs,list) and bool(refs) and set(refs)<=sids,mid+': sourceRefs unresolved')
  require(isinstance(m.get('tags',[]),list),mid+': tags must be array')
  for item in m.get('media',[]):
   src=item.get('src','');require(bool(re.fullmatch(r'(?:https://[^\s<>\"\']+|assets/[A-Za-z0-9_./-]+)',src)) and '..' not in src.split('/'),'media must use public https or safe assets path')
  vs=m.get('variables',{});require(isinstance(vs,dict) and all(isinstance(x,str) and isinstance(y,str) for x,y in vs.items()),mid+': variables must be text object')
  if isinstance(vs,dict):
   for key in re.findall(r'\{\{([^{}]+)\}\}',m.get('body','')): require(key in vs,mid+': undefined variable '+key)
  for r in rr if isinstance(rr,list) else []:
   if not isinstance(r,dict):e.append(mid+': invalid record');continue
   rid=r.get('id','');require(bool(ID.fullmatch(rid)) and rid not in seen,'invalid/duplicate ID: '+rid);seen.add(rid);targets.add(rid)
   require(bool(r.get('title')),rid+': title required')
   require(isinstance(r.get('path',[]),list) and all(isinstance(x,str) and x for x in r.get('path',[])),rid+': path must retain actual hierarchy')
   refs=r.get('sourceRefs',m.get('sourceRefs',[]));require(isinstance(refs,list) and bool(refs) and set(refs)<=sids,rid+': sourceRefs unresolved')
   for key in ('standard','pitfall','basis','priority'):require(isinstance(r.get(key,''),str),rid+': '+key+' must be text')
   require(isinstance(r.get('redline',False),bool),rid+': redline must be boolean')
 mids={m.get('id') for m in mods if isinstance(m,dict)}
 for rel in d.get('relationships',[]):
  require(rel.get('from') in mids and rel.get('to') in mids,'relationship endpoint unresolved')
  require(rel.get('kind') in ('sequence','dependency','related'),'relationship kind invalid')
 uids=set()
 for u in units:
  uid=u.get('id',''); require(bool(ID.fullmatch(uid)) and uid not in uids,'invalid/duplicate source unit');uids.add(uid)
  require(u.get('sourceId') in sids,'source unit references unknown source')
  status=u.get('disposition');require(status in ('included','merged','excluded','pending'),'source disposition invalid')
  ts=u.get('targets',[]); require(isinstance(ts,list) and set(ts)<=targets,'source unit target unresolved')
  if status in ('included','merged'):require(bool(ts),'adopted source unit needs target')
  else:require(bool(u.get('reason')),'excluded/pending source needs reason')
 used={t for u in units if u.get('disposition') in ('included','merged') for t in u.get('targets',[])}
 require(targets<=used,'unmapped content targets: '+','.join(sorted(targets-used)))
 for key,n in [('moduleCount',len(mods)),('recordCount',len(records(d)))]:
  if key in d.get('expected',{}): require(d['expected'][key]==n,'expected '+key+' mismatch')
 # These inputs become public; content privacy also requires a semantic review.
 raw=canonical(d)
 require(not re.search(r'\b(?:ghp_|github_pat_|sk-proj-)[A-Za-z0-9_]{15,}',raw),'credential-like material found')
 return e

def merge(existing,incoming):
 result=copy.deepcopy(incoming);old={m['id']:m for m in existing['modules']};changes={c['id']:c for c in incoming.get('changes',[])}
 for m in incoming['modules']:
  mid=m['id']
  if mid in old and digest(old[mid])!=digest(m):
   c=changes.get(mid,{})
   if c.get('action')!='update' or c.get('previousHash')!=digest(old[mid]) or not c.get('reason'):raise ValueError('explicit revision decision required for '+mid)
  old[mid]=m
 for mid,c in changes.items():
  if c.get('action')=='remove':
   original=next((m for m in existing['modules'] if m['id']==mid),None)
   if not original or c.get('previousHash')!=digest(original) or not c.get('reason'):raise ValueError('invalid removal decision: '+mid)
   old.pop(mid,None)
 result['modules']=list(old.values())
 for key in ('sources','sourceUnits'):
  rows={x['id']:x for x in existing.get(key,[])};rows.update({x['id']:x for x in incoming.get(key,[])})
  result[key]=list(rows.values())
 removed=set(m['id'] for m in existing['modules'])-set(old)
 removed.update(r['id'] for m in existing['modules'] if m['id'] not in old for r in m.get('records',[]))
 for u in result['sourceUnits']:
  u['targets']=[t for t in u.get('targets',[]) if t not in removed]
  if u.get('disposition') in ('included','merged') and not u['targets']:u.update(disposition='excluded',reason='Removed by explicit revision decision')
 if 'relationships' not in incoming:result['relationships']=[r for r in existing.get('relationships',[]) if r['from'] in old and r['to'] in old]
 return result

def pages_url(p):return p.get('pagesUrl','https://'+p['repo'].split('/')[0]+'.github.io/'+p['repo'].split('/')[1]).rstrip('/')
def emit_json(d): return json.dumps(d,ensure_ascii=False,indent=2)+'\n'
def build(d,out):
 out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
 prior=out/'knowledge.json'
 if prior.exists():
  existing=load(prior)
  if existing!=d:d=merge(existing,d)
 errors=validate(d)
 if errors:raise ValueError('\n'.join(errors))
 p=d['project'];rev=revision(d);rs=records(d)
 idx={'schemaVersion':1,'revision':rev,'total':len(d['modules']),'recordCount':len(rs),'items':[]}
 for m in d['modules']:
  idx['items'].append({k:m[k] for k in ('id','title','summary','category','tags') if k in m}|{'searchText':' '.join([m.get('body',''),canonical(m.get('records',[]))])})
 compiled=copy.deepcopy(d);compiled['revision']=rev;compiled['stats']={'modules':len(d['modules']),'records':len(rs)}
 compiled['sources']=[public_source(s) for s in d['sources']]
 allfiles={};allfiles['knowledge.json']=emit_json(d)
 allfiles['registries/index.json']=emit_json(idx)
 for m in d['modules']:allfiles['registries/items/'+m['id']+'.json']=emit_json(m)
 allfiles['registries/bundle.js']='window.KNOWLEDGE_DATA = '+canonical(compiled).replace('<','\\u003c')+';\n'
 for m in d['modules']:
  lines=['# '+m['title'],'',m.get('body','')]
  for r in m.get('records',[]):
   lines+=['','## '+r['id']+' · '+r['title'],'','层级：'+' → '.join(r.get('path',[]))]
   lines+=['- '+label+'：'+r.get(k,'') for label,k in [('达标标准','standard'),('雷区/例外','pitfall'),('依据','basis'),('优先级','priority')]]
  allfiles['domains/'+m['id']+'.md']='\n'.join(lines)+'\n'
 config={'brand':{'name':p['name'],'repo':p['repo'],'pagesUrl':pages_url(p)},'template':p.get('template','ops-sop'),'revision':rev}
 allfiles['workbench.config.json']=emit_json(config)
 allfiles['.nojekyll']='';allfiles['.gitignore']='node_modules/\n.env\n*.log\n'
 # Copy a self-contained rebuild engine and its approved assets, preserving source provenance.
 allfiles['scripts/workbench.py']=Path(__file__).read_text()
 allfiles['scripts/build-registry.mjs']="import {spawnSync} from 'node:child_process';\nconst r=spawnSync('python3',['scripts/workbench.py','build','knowledge.json','--output','.'],{stdio:'inherit'});process.exit(r.status??1);\n"
 allfiles['.github/workflows/deploy-pages.yml']=(BASE/'assets/deploy-pages.yml').read_text()
 allfiles['package.json']=emit_json({'private':True,'scripts':{'build':'node scripts/build-registry.mjs'}})
 allfiles['README.md']='# '+p['name']+'\n\n'+p['description']+'\n\n## 在线入口\n\n'+'\n'.join('- '+label+': '+pages_url(p)+suffix for label,suffix in [('展示主页','/'),('完整内容','/workbench/content.html'),('检索工作台','/workbench/'),('静态索引','/registries/index.json')])+'\n\n## 本地生产\n\n从仓库根目录运行 `python3 phase-b/03_local_web_workbench/server.py`，打开 http://127.0.0.1:8787。其余模块和依赖见[本地运行说明](phase-b/README.md)。原始架构图和部署包位于[附件目录](assets/downloads/)。\n\n## 更新知识工作台\n\n修改 `knowledge.json`，然后运行 `node scripts/build-registry.mjs`。核对记录保存在当前浏览器，并可导出交接。页面采用用户的 OPS·SOP 工作台模板。\n'
 css=(BASE/'assets/site.css').read_text();js=(BASE/'assets/site.js').read_text()
 allfiles['assets/site.css']=css;allfiles['assets/site.js']=js
 allfiles['assets/templates/'+p.get('template','ops-sop')+'.css']=(BASE/'assets/templates'/ (p.get('template','ops-sop')+'.css')).read_text()
 # The engine is copied with exactly the assets it needs for later CI rebuilds.
 for file in ('site.css','site.js','deploy-pages.yml'):
  allfiles['assets/'+file]=(BASE/'assets'/file).read_text()
 for name in ('ops-sop','jiyu'):allfiles['assets/templates/'+name+'.css']=(BASE/'assets/templates'/(name+'.css')).read_text()
 for dest,page in [('index.html','home'),('workbench/index.html','search'),('workbench/content.html','content'),('workbench/sop-preview.html','content')]:
  rel='./' if dest=='index.html' else '../'
  allfiles[dest]='<!doctype html>\n<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="knowledge-revision" content="'+rev+'"><title>'+html.escape(p['name'])+'</title><link rel="stylesheet" href="'+rel+'assets/site.css"><link rel="stylesheet" href="'+rel+'assets/templates/'+p.get('template','ops-sop')+'.css"></head><body data-page="'+page+'"><div id="app"><p>正在加载内容…</p></div><script src="'+rel+'registries/bundle.js"></script><script src="'+rel+'assets/site.js"></script></body></html>\n'
 local_assets=([p['logo']] if p.get('logo') else [])+[x['path'] for x in p.get('downloads',[])]+[x['src'] for m in d['modules'] for x in m.get('media',[]) if x['src'].startswith('assets/')]
 for asset in local_assets:
  f=(out/asset).resolve()
  if out not in f.parents or not f.is_file():raise ValueError('copy adopted asset into output before build: '+asset)
 marker=out/'.workbench-generated.json';old=load(marker) if marker.exists() else {}
 approved=set(old.get('files',[]))
 for rel,content in allfiles.items():
  f=out/rel
  if out not in f.resolve().parents or f.is_symlink():raise ValueError('unsafe generated output path: '+rel)
  if f.exists() and rel not in approved and f.read_text(encoding='utf-8')!=content:raise ValueError('unmanaged file would be overwritten: '+rel)
 # All contracts/conflicts checked before mutation. Old generated items only are removed.
 for rel in approved-set(allfiles):
  f=(out/rel).resolve()
  if out not in f.parents:raise ValueError('invalid generated-file manifest')
  if not re.fullmatch(r'(?:domains/[A-Za-z0-9_-]+\.md|registries/items/[A-Za-z0-9_-]+\.json)',rel):raise ValueError('unexpected stale manifest entry: '+rel)
  if f.is_file():f.unlink()
 for rel,content in allfiles.items():
  f=out/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(content,encoding='utf-8')
 marker.write_text(emit_json({'version':1,'revision':rev,'files':sorted(allfiles)}),encoding='utf-8')
 return {'status':'PASS','errors':0,'modules':len(d['modules']),'records':len(rs),'revision':rev,'output':str(out)}

def check_live(d):
 expected=revision(d);base=pages_url(d['project']);result=[]
 for suffix in ('/','/workbench/content.html','/workbench/','/registries/index.json'):
  url=base+suffix
  try:
   with urllib.request.urlopen(url,timeout=25) as res:
    text=res.read().decode();same=(json.loads(text).get('revision')==expected) if suffix.endswith('.json') else ('content="'+expected+'"') in text
    result.append({'url':url,'status':res.status,'sameRevision':same})
  except Exception as ex:result.append({'url':url,'error':str(ex),'sameRevision':False})
 return {'status':'PASS' if all(r.get('status')==200 and r['sameRevision'] for r in result) else 'FAIL','results':result}

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('command',choices=['validate','build','manifest','check-live']);ap.add_argument('input');ap.add_argument('--output');a=ap.parse_args()
 try:
  d=load(a.input)
  if a.command=='manifest':result={m['id']:digest(m) for m in d['modules']}
  elif a.command=='build':
   if not a.output:ap.error('--output required')
   result=build(d,a.output)
  else:
   errors=validate(d)
   if errors:raise ValueError('\n'.join(errors))
   result=check_live(d) if a.command=='check-live' else {'status':'PASS','errors':0,'modules':len(d['modules']),'records':len(records(d)),'scope':'declared structure, references and coverage only; source truth and browser require review'}
  print(json.dumps(result,ensure_ascii=False));return 1 if result.get('status')=='FAIL' else 0
 except (ValueError,KeyError,TypeError,OSError) as ex:print(json.dumps({'status':'FAIL','error':str(ex)},ensure_ascii=False));return 1
if __name__=='__main__':sys.exit(main())
