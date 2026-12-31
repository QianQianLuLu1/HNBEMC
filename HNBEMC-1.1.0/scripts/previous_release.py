"""Verify the frozen input package and the copies used for comparison."""
from pathlib import Path
import argparse, json
from package_release import ROOT, sha, parse, fail_unless

REPORT=ROOT/'reports/1.0.0_保留核查.json'
MANIFEST=ROOT/'reports/1.0.0_文件基线.sha256'
PREVIOUS=ROOT.parent/'HNBEMC-1.0.0'
def proof():
    old=parse(MANIFEST.read_text('utf8'))
    fail_unless(len(old)==481,'1.0.0 清单范围有误')
    used={'data/v100_poses.json':'data/photo_poses.json',
          'reports/1.0.0_复投基线.json':'reports/照片特征复投.json',
          'reports/1.0.0_精度基线.json':'reports/实景精度对比.json',
          'reports/1.0.0_场景基线.json':'reports/check_final.json',
          'reports/1.0.0_逐点基线.csv':'reports/实景精度逐点.csv'}
    used.update({p:p for p in json.loads((ROOT/'references/index.json').read_text('utf8'))})
    for p in (ROOT/'assets/v100').glob('**/*.png'):
        if p.name.startswith('EX_'):continue
        sub='renders' if p.parent.name=='full' else ('reports/实拍复核' if p.name.startswith('REF_') else 'reports/最终预览')
        used[p.relative_to(ROOT).as_posix()]=sub+'/'+p.name
    fail_unless(len(used)==188,'基线副本数量有误')
    for rel,origin in used.items():
        fail_unless(sha(ROOT/rel)==old[origin],rel+' 与前版清单不符')
    return old,used

def run(originals=False):
    old,used=proof()
    if originals:
        fail_unless(sha(MANIFEST)==sha(PREVIOUS/'文件校验.sha256'),'旧目录清单有改变')
        for rel,h in old.items():
            fail_unless(sha(PREVIOUS/rel)==h,'源目录发生变更 '+rel)
        archives={}
        for d in [ROOT.parent,ROOT.parent/'dist']:
            z=d/'HNBEMC-1.0.0.zip'
            if not z.is_file():continue
            value,name=z.with_suffix('.zip.sha256').read_text('utf-8-sig').strip().split(None,1)
            fail_unless(name==z.name and sha(z)==value,'历史压缩包与对应文件不符 '+str(z))
            archives[z.relative_to(ROOT.parent).as_posix()]=value
        out={'版本':'1.0.0','旧工程文件数':len(old),'与清单一致数':len(old),
            '旧清单SHA256':sha(MANIFEST),'旧完整工程SHA256':old['blender/HNBEMC-1.0.0.blend'],
            '本版沿用资料数':len(used),'新文件至旧文件':used,'已核对的旧压缩包':archives,
            '说明':'原工程旁逐项只读核对。旧压缩包由各自同目录的 SHA-256 校验。旧版 17 幅同站补渲由旧存档生成，不属于原清单。'}
        REPORT.write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    else:
        out=json.loads(REPORT.read_text('utf8'))
        fail_unless(out['新文件至旧文件']==used and out['旧清单SHA256']==sha(MANIFEST),'基线核查记录不符')
    print('旧文件清单',len(old),'已核对本版内的来源副本',len(used),'核对旧工程原目录',originals)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--originals',action='store_true',help='同时复核同级 1.0.0 源目录并生成核查记录')
    run(p.parse_args().originals)
