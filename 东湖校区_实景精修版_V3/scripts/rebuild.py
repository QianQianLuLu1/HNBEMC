"""Python 3.12, avoids overwriting original .blend files by default."""
from pathlib import Path
import argparse,os,sys,subprocess
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
def call(cmd):
    print('>',subprocess.list2cmdline([str(c) for c in cmd]),flush=True)
    env=dict(os.environ,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    subprocess.run(cmd,cwd=ROOT,env=env,check=True)
def main():
    ap=argparse.ArgumentParser(description='东湖校区 · 构建和验证')
    ap.add_argument('action',choices=['white','detail','final','all','data','map','check','preview','render','fetch','review'])
    ap.add_argument('--blender',default=os.environ.get('BLENDER_EXE','D:/Blender/blender.exe'))
    ap.add_argument('--carry',type=Path,help='源文件，带入手工精修集合')
    ap.add_argument('--file',type=Path,help='预览、验证、实拍对照或渲染时指定已有工程')
    ap.add_argument('--shots',type=int,nargs='+',choices=range(1,15))
    ap.add_argument('--group',help='输出到预览或渲染目录下的子文件夹')
    photo_args=ap.add_mutually_exclusive_group()
    photo_args.add_argument('--photos',nargs='+',help='实拍对照机位名，例如 library_east 或 avenue')
    photo_args.add_argument('--all-photos',action='store_true',help='按参照原图尺寸渲染全部实拍机位')
    ap.add_argument('--match-size',action='store_true',help='指定实拍机位时使用原照片尺寸和正式采样')
    ap.add_argument('--overwrite',action='store_true',help='替换同名生成工程')
    args=ap.parse_args()
    for folder in ('reports','data','renders','blender','references'):(ROOT/folder).mkdir(exist_ok=True)
    def py(file):
        call([sys.executable,'-X','utf8','scripts/'+file+'.py'])
    bc=[args.blender,'-b','-t','7','--factory-startup']
    def blender(stage,file=None,carry=None):
        name={'white':'01_校园白模','detail':'02_建筑精修','final':'东湖校区_实景精修版_V3'}[stage]
        if file is None:
            cmd=bc+['--python-exit-code','1','-P','scripts/build_campus.py','--',stage]
            if args.overwrite:cmd+=['--overwrite']
            if stage=='final':
                if not carry and not (ROOT/'blender'/(name+'.blend')).exists():
                    source=ROOT.parent/'东湖校区_实景精修版'/'blender'/'东湖校区_实景精修版.blend'
                    if source.exists(): carry=source
                if carry:cmd+=['--carry',str(carry.resolve())]
            call(cmd)
            file=max((ROOT/'blender').glob(name+'*.blend'),key=lambda f:f.stat().st_mtime_ns)
        checks=['-P','scripts/check_scene.py']
        if stage=='final':checks.extend(['-P','scripts/check_overlay.py'])
        call(bc+[str(file),'--python-exit-code','1']+checks+['--',stage])
        call([sys.executable,'-X','utf8','scripts/check_footprint.py',stage])
        if stage=='final':
            py('check_clearance')
            py('accuracy')
        print('工程自检完成',file)
        return file
    action=args.action
    if action=='fetch':py('sources')
    if action in ('data','all'):
        if any(not (ROOT/'data'/n).exists() for n in ('osm_raw.json','lake.json','surroundings_osm.json')):py('sources')
        for cmd in ('prepare_data','survey','identity_data','grounds','district_data','check_data'):py(cmd)
    if action in ('white','detail','final','all'):
        for s in (['white','detail','final'] if action=='all' else [action]):blender(s,carry=args.carry)
    if action in ('map','all'):py('siteplan')
    file=(args.file or ROOT/'blender'/'东湖校区_实景精修版_V3.blend').resolve()
    if action=='review':
        if not file.is_file():ap.error('工程不存在 '+str(file))
        call([args.blender,str(file),'-P',str(ROOT/'scripts/photo_overlay.py')])
    if action=='check':
        py('check_data');blender('final',file=file)
    if action in ('render','preview'):
        if args.group and (Path(args.group).name!=args.group or args.group in ('.','..')):ap.error('只允许单层输出文件夹名')
        if args.photos or args.all_photos:
            import json
            names=json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))
            if args.all_photos:args.photos=list(names)
            if set(args.photos)-names.keys():ap.error('请核查对照机位名')
        indices=args.shots or ([] if args.photos else [*range(1,9),10,11,12,13,14])
        options=['preview'] if action=='preview' else []
        if args.all_photos or args.match_size:options.append('same-size')
        call(bc+[str(file),'--python-exit-code','1','-P','scripts/render.py','--']+
             options+[str(n) for n in indices]+['ref='+k for k in args.photos or []]+
             (['dir='+args.group] if args.group else []))
if __name__=='__main__':main()
