"""Build a fresh comparison project without changing the source or consulting a map service."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from package_release import NAME, ROOT, files, sha

INPUTS = set('lake.json osm_raw.json surroundings_osm.json baseline_poses.json '
             'baseline_display.json v100_poses.json baseline_camera_frames.json '
             'corrections.json plan_readings.json vertical_readings.json '
             'glo30_window.json plant_care.json'.split())
HISTORY = ('原版','原工程','1.0.0_', '对照版_', '树木净空_调整前', '测绘检查说明',
           '1.1.0_路面修改前','1.1.0_楼翼修改前','1.1.0_外装修改前','1.1.0_外机修改前')


def inputs():
    names=[]
    for rel in files():
        path=Path(rel)
        if (rel.startswith(('scripts/','references/','assets/v100/','assets/baseline/')) or
            (path.parent.name=='assets' and path.name not in ('map-data.js','atlas-data.js')) or
            (path.parent.name=='data' and path.name in INPUTS) or
            rel in ('LICENSE','README.md','requirements.txt','成果对照.html') or
            (path.parent.name=='reports' and path.name.startswith(HISTORY))):
            names.append(rel)
    if {s[5:] for s in names if s.startswith('data/')}!=INPUTS:
        raise ValueError('缺少离线基础数据')
    return names


def seed(dest):
    dest=dest.resolve()
    if dest==ROOT or dest.is_relative_to(ROOT) or dest.exists():
        raise ValueError('请在工程以外指定一个尚不存在的复建目录')
    records=inputs()
    work=dest/NAME
    dest.mkdir(parents=True,exist_ok=False)
    # A dedicated empty parent prevents fallback to a sibling's old .blend.
    for name in ('blender','reports/几何记录','renders','reports/补充视角','assets/views'):
        (work/name).mkdir(parents=True,exist_ok=True)
    manifest={}
    for name in records:
        src=ROOT/name
        p=work/name
        p.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,p)
        if sha(src)!=sha(p):
            raise ValueError('资料复制不一致 '+name)
        manifest[name]=sha(p)
    (dest/'基础资料.sha256').write_bytes(''.join(f'{h}  {k}\n' for k,h in manifest.items()).encode('utf8'))
    print('复建目录',work,'离线源文件',len(records),'基础数据',len(INPUTS),flush=True)
    return work


def run(dest,blender):
    # Import before the long build so missing dependencies fail immediately.
    from repeat_verify import check
    work=seed(dest)
    env=dict(os.environ, PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1',
             OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    deps=next((p for p in (ROOT/'.deps',ROOT.parent/'.deps') if p.is_dir()),None)
    if deps:
        env['PYTHONPATH']=os.pathsep.join(filter(None,[str(deps),env.get('PYTHONPATH')]))
    if blender:
        env['BLENDER_EXE']=str(blender.resolve(strict=True))
    base=[sys.executable,'-B','-X','utf8','scripts/rebuild.py']
    for command in (['all','--overwrite'],['preview','--shots','2','7','13','--group','复建抽查']):
        subprocess.run(base+command,cwd=work,env=env,check=True)
    report=check(work,match_review_copy=False)
    target=work.parent/'本次复建结果.json'
    with target.open('x',encoding='utf8') as out:
        json.dump(report,out,ensure_ascii=False,indent=2,allow_nan=False)
        out.write('\n')
    print('已完成独立复建并回读校验',target,flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description='从基础资料离线复建，另存对照结果。原有工程及外业记录均不改动。')
    cli.add_argument('dest',type=Path,help='工程文件夹外一个不存在的目录')
    cli.add_argument('--blender',type=Path,help='Blender 可执行文件，默认沿用 BLENDER_EXE 或重建脚本设置')
    a=cli.parse_args()
    run(a.dest,a.blender)
