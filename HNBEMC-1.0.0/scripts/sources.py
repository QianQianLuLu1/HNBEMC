"""Download references from public sources once. Cached files remain usable offline."""
from pathlib import Path
import concurrent.futures as cf, json, sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import requests
refs = {
'data/osm_raw.json':'https://api.openstreetmap.org/api/0.6/map.json?bbox=113.08280,28.18580,113.09380,28.19200',
'data/lake.json':'https://api.openstreetmap.org/api/0.6/relation/22944453/full.json',
'references/maps/exam2024.jpg':'https://i7.youzy.cn/umedia/photos/1015/scout/250212_821a91baf087436da240e7f99b5fe43f_ff0eaface02047ba38cfced1240af4a3.jpg',
'references/maps/east.png':'https://rsj.changsha.gov.cn/rszc/rsrc_131369/gkzk_131379/zgks_131382/202409/W020240906391476631078.png',
'references/maps/fence.jpg':'https://dfs.hnbemc.edu.cn//2023/07/28/20230728135647094zylnv1.jpg',
'references/panoramas/krpano.xml':'https://www.hnbemc.edu.cn/vr/krpano.xml'}
for i,name in enumerate(('gate_east','library_east','library_west','gym','lida','zhixin','zhiguang','boda','academic1','academic2','lake','avenue','track','stone','court')):
    f='101523950wvm2p7 102142077sk25lp 113210042n8ml7g 110957701fullzc 104021946lk7al1 102824420xinwxz 1105328171l45yi 103845547xv942z 110903356wfu6xz 1129271371kfcj4 104306015lf48wg 102458247n3p2sw 105919227ra5fn5 11040400362vb2e 1425121676ix5t5'.split()[i]
    refs[f'references/campus_photos/{name}.jpg']='https://dfs.hnbemc.edu.cn//2026/03/16/20260316'+f+'.jpg'
for name,id in zip(('inscription','bust','motto'),('175133991p9mtzb','1756555328sdj7m','175727237f9nrrh')):
    refs[f'references/campus_photos/{name}.jpg']='https://dfs.hnbemc.edu.cn//2026/09/24/20260924'+id+'.jpg'
for k in (1,56,45,50,52,53,30,43,46,47,48,49,51,54,55):
    for side in ('frbld' if k==1 else 'rb' if k==56 else 'frbl'):
        refs[f'references/panoramas/{k}_{side}.jpg']=f'https://www.hnbemc.edu.cn/vr/images/{k}/img/pano_{side}.jpg'
# East Lake stadium, recent school photographs. Use for visual study only.
for filename,photo in [('track_north','20261120102934388xp136n'),('track_west','20261120102937637zxn1ug')]:
    refs['references/campus_photos/'+filename+'.jpg']='https://dfs.hnbemc.edu.cn//2026/11/20/'+photo+'.jpg'
refs['references/campus_photos/apartment_site.jpg']='https://dfs.hnbemc.edu.cn//wordimp/b7y/channel/407/65763/image4.jpeg'
refs['references/maps/header.png']='https://dfs.hnbemc.edu.cn//template/530/images/2024hnbemc_logo.png'
refs['references/maps/school_identity.png']='https://dfs.hnbemc.edu.cn//2026/10/26/20261026151653117aptgda.png'
refs['data/surroundings_osm.json']='https://api.openstreetmap.org/api/0.6/map.json?bbox=113.07540,28.17928,113.10145,28.19992'
refs.update({k:v['url'] for k,v in json.loads((ROOT/'references/近期外景.json').read_text('utf8')).items()})
def fetch(item):
    f,url=item
    dest=ROOT/f
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():return
    for proxy in ([True,False,True] if '.json' in f else [False,True,False]):
        try:
            s=requests.Session();s.trust_env=proxy
            r=s.get(url,timeout=16,headers={'User-Agent':'DonghuCampusStudy/1.0 (Blender architectural reference)'})
            r.raise_for_status()
            if f.endswith('.json'):assert r.json()['elements']
            elif f.endswith('.xml'):assert b'<krpano' in r.content
            else:assert r.content[:2] in [b'\xff\xd8',b'\x89P']
            dest.write_bytes(r.content)
            print(f,len(r.content),flush=True);return
        except Exception as err:reason=str(err)
    print('Unavailable',f,reason)
if __name__=='__main__':
    (ROOT/'references').mkdir(exist_ok=True)
    (ROOT/'references'/'index.json').write_text(json.dumps(refs,ensure_ascii=False,indent=2),encoding='utf-8')
    with cf.ThreadPoolExecutor(4) as ex:list(ex.map(fetch,refs.items()))
