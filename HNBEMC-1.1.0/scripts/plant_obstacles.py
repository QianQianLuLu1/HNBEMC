"""Material roles in mixed mesh batches for planting clearance inspection.
Tag colour-only materials in their own batches, never by colour alone.
"""
NATURAL=set('bankCover bankSoil clippedBox clippedLoropetalum dirt dryLawn grassWeft groveSoil groveLitter groveBlades guangTurf lawn lobbyGrass medianLawn soil wine xinTurf grass grass2 littoral'.split())
BARK={'#5A4D32','#675342','#67503D'}
HEDGES={'#354C16','#431D2A','#432C38','#486218','#556C17','#657D1A','#672838','#676E28','#6A8325','#6B3F3E','#718625','#782832','#8F932D','#98A737'}
HEDGE_ROWS=('东门｜边缘花槽','修业大道｜弧线','图书馆西广场｜弧池边','立达楼｜门廊下车道',
            '老教学区｜拱棚','致广楼｜庭院草坪','知新楼｜球形黄杨','致美楼｜通往图书馆')
PLANT_COLOURS={
    # Retain the colour keys used for grass and leaves in the archived
    # pre-adjustment geometry so that the reference record is reproducible.
    '北弯道｜树下覆土':'434E29 6D753C 77602F 968135 A18954 AB873E B0984E',
    '知新楼｜南侧草坪':'BD9C49 998548 B46F2B 95722D',
    '一教｜行道树根圈':'61431D 805538 997539',
    '东广场｜红叶带枝叶':'522D20 734332 814B35 A85A3B',
    '东直道｜树池、灰绿拼砖':'594832 5B4635 644427 78713A 806233 92733F 945732 976425',
    '修业大道｜校训石所在':'546526 64743A 687529 909139',
    '图书馆东广场｜石砌圆树池':'A9783E C69335 D5A551 DEAC39 E1BB6A',
    '知新楼｜球形黄杨':'1D411D 425C25 78813B 5A4D32',
    '立达楼｜门廊下车道':'675342',
    '时新楼候选｜西侧门坪':'67503D',
    '秋季｜零星落叶':'838132 9B762F 8B652F',
    '致美楼｜入口嵌线、棕榈':'1D411D 2F4B18 344E1D 355D21 425C25 435922 443426 496724 55792D 584331 59422B 596D23 625040 78813B 79613E 7A5D46 7A8933 806849 828D36 8B8947 9A805F',
    '致美楼｜通往图书馆':'3B4F23 44521E 576322 596918 686C21 73822F',
    '西南弯道｜树池、栏边':'5F732F 6F7636 7C8D32'
}

def hard(object_name,material):
    m=material.removeprefix('MAT_')
    if not m.startswith('#'):return m not in NATURAL
    if m in HEDGES and any(t in object_name for t in HEDGE_ROWS):return False
    return not any(t in object_name and m[1:]in colours.split() for t,colours in PLANT_COLOURS.items())

def hard_materials(r):
    return [m for m in r['障碍材质'] if hard(r['障碍'],m)]

