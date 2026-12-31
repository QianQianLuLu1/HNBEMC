"""Optional independent-field diagnostics for one specified unit. No grade decision."""
import argparse,math,json,statistics
from pathlib import Path
from survey_check import evaluate,read,R

GUIDE='https://std.samr.gov.cn/db/search/stdDBDetailed?id=1D6E1CB47C0DA37EE06397BE0A0AA8E2'
def dimension(pairs,allowed,method):
    if method not in ('high','peer'):raise ValueError('明确采用高精度或同精度检测')
    if not math.isfinite(allowed)or allowed<=0:raise ValueError('允许中误差应为正的有限米数')
    limit=2*allowed*(math.sqrt(2)if method=='peer'else 1.)
    if not math.isfinite(limit):raise ValueError('允许中误差过大')
    within=[];flagged=[]
    for rid,v in pairs:
        if not math.isfinite(v):raise ValueError('非有限较差 '+rid)
        if abs(v)>limit and not math.isclose(abs(v),limit,rel_tol=0,abs_tol=1.e-9):
            flagged.append({'点位ID':rid,'较差_m':v})
        else:within.append(v)
    n=len(within)
    stats={'允许中误差_m':allowed,'粗差筛查界线_m':limit,'有值点数':len(pairs),
        '界内数量':n,'粗差候选':flagged,'超界百分数':round(100*len(flagged)/len(pairs),5)if pairs else None,
        '超界占比大于5%':(len(flagged)*20>len(pairs)) if pairs else None,
        '界内有符号平均_m':statistics.fmean(within) if n else None,
        '界内绝对值平均_m':statistics.fmean(abs(x)for x in within) if n else None,
        '界内中误差绝对值_m':None,'中误差超限':None}
    if n>20:
        m=math.sqrt(statistics.fmean(v*v for v in within)/(2 if method=='peer' else 1))
        stats['界内中误差绝对值_m']=m
        stats['中误差超限']=m>allowed and not math.isclose(m,allowed,abs_tol=1e-9,rel_tol=0.)
        stats['提示']='按界内有效数计算。粗差候选需逐一核查。'
    elif n==20:
        stats['提示']='有效数恰为 20，所查 5.5.4 未明确等号情形。保留平均值，待技术设计明确。'
    elif n>0:
        stats['提示']='有效数少于 20，列示较差的两种均值，按技术设计核准平均口径。'
    else:
        stats['提示']='没有界内独立实测值。'
    return stats

def assess(records,unit,method,xy=None,z=None):
    if not unit.strip():raise ValueError('请注明检测统计单元')
    if xy is None and z is None:raise ValueError('至少提供一项允许中误差')
    d=evaluate(records)
    tests=[r for r in d['逐点']if r['独立检查']=='是']
    summaries={}
    for label,key,value in (('平面','水平差_m',xy),('高程','dZ_m',z)):
        if value is not None:
            summaries[label]=dimension([(r['点位ID'],r[key])for r in tests if key in r],value,method)
    links=[]
    lookup={r['点位ID']:r for r in tests if 'dZ_m' in r}
    for upper,lower,name in [('D003','D001','东门南柱'),('D004','D002','东门北柱'),
         ('D030','D032','致美楼西侧檐底与梯下'),('D031','D033','致美楼东侧檐底与梯下')]:
        if upper not in lookup or lower not in lookup:continue
        a,b=lookup[upper],lookup[lower]
        if a['高程换算依据']!=b['高程换算依据'] or a.get('工程零面同基准高程_m')!=b.get('工程零面同基准高程_m'):
            links.append({'部位':name,'点号':[upper,lower],'状态':'高程换算依据或参考高程不一致，未算高差'})
            continue
        delta=a['dZ_m']-b['dZ_m']
        height=a['换算后实测本地Z_m']-b['换算后实测本地Z_m']
        links.append({'部位':name,'点号':[upper,lower],'实测两点高差_m':height,
            '模型两点高差_m':height+delta,'高差之差_m':delta})
    return {'参考':'DB43/T 3008—2024 第 5.5 节、表 4 与表 5，按提交者声明的检测方式试算',
        '来源':GUIDE,'统计单元':unit,'方式':'同精度检测' if method=='peer'else '高精度检测',
        '独立记录筛查':summaries,'构件上下点对读':links,'全部原始比较':d,
        '说明':'平面按两分量合成距离，高程按模型减实测。以绝对值筛查，恰等于界线的点参加统计。两点高差未必对应法定建筑高度。相同单元、点位独立性、同名性、基准、地表和非地表分布、粗差、等级与样本适用性须人工复查。未评定产品或检验批等级。'}

def main():
    cli=argparse.ArgumentParser(description='单个明确统计单元的独立观测检查。允许中误差取批准技术设计。')
    cli.add_argument('csv',type=Path)
    cli.add_argument('--unit',required=True)
    cli.add_argument('--method',choices=('high','peer'),required=True,help='high 高精度，peer 同精度')
    cli.add_argument('--m-xy',type=float,help='平面允许中误差，米')
    cli.add_argument('--m-z',type=float,help='高程允许中误差，米')
    cli.add_argument('--out',type=Path,help='新建结果文件，不覆盖既有记录')
    args=cli.parse_args()
    try:
        output=assess(read(args.csv),args.unit,args.method,args.m_xy,args.m_z)
        body=json.dumps(output,ensure_ascii=False,indent=1,allow_nan=False)
        if args.out:
            with args.out.open('x',encoding='utf8')as f:f.write(body+'\n')
    except (KeyError,ValueError,OSError,OverflowError) as e:cli.error(str(e))
    print(body)
if __name__=='__main__':main()
