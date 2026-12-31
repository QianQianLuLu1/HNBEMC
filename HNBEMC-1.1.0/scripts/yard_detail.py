"""The small tiled annex, side return and fittings visible in cubemap 43_f."""
from kit import *
from training_yard import EDGE,ANNEX,SPURS,LOBBY
TILE='trainingTile'
def annex():
    group('时新楼候选｜低翼侧间及方柱门廊','教学与实训',
        {'照片':'43_f 低檐、方柱及平顶侧门', '推估':'位置由图书馆北侧及 43 全景推算，仅作附属构件。侧间背面和屋顶待核，无底图独立图斑。'})
    a,b,y,w=EDGE
    hi=3.868
    # A single-storey rectangular return with overhanging ceramic fascia.
    slab(ANNEX,.001,.251,'trainingStone')
    slab(ANNEX,.251,3.246,'#BBBEB5')
    outline=[(113.47,153.90),(123.935,153.90),(123.935,159.36),(116.64,159.36),
             (116.64,162.29),(113.47,162.29)]
    slab(outline,3.246,3.383,'cream')
    over=[(113.11,153.90),(124.238,153.90),(124.238,159.693),(116.995,159.693),
          (116.995,162.591),(113.11,162.591)]
    slab(over,3.383,3.643,TILE)
    slab(over,3.643,3.66,'terrace')
    for p,q in zip(over,over[1:]+over[:1]):
        bar((*p,3.691),(*q,3.691),.125,.276,TILE)
        bar((*p,3.846),(*q,3.846),.151,.044,'stone')
        bar((*p,3.38),(*q,3.38),.073,.037,'silver')
    # Shaded threshold has a dark double door, aluminum strips and grille.
    box(115.08,y+.057,1.412,2.19,.114,2.549,'inset')
    for k in (-1,1):
        u=115.08+k*.513
        box(u,y+.125,1.227,1.02,.065,2.168,'glass3')
        box(u,y+.166,.348,.97,.027,.321,'#595A57')
        for s in (-1,1):box(u+s*.496,y+.172,1.226,.035,.074,2.134,'silver')
        for h in (.15,.57,2.29,2.652):box(u,y+.174,h,.992,.079,.03,'brushed')
        bar((u-k*.384,y+.267,.877),(u-k*.384,y+.267,1.367),.035,.025,'silver')
    for i in range(12):box(114.104+.177*i,y+.128,2.459,.018,.021,.322,'silver')
    slab([(113.33,y),(116.91,y),(116.91,162.25),(113.33,162.25)],.006,.122,'trainingStone')
    for k,x in enumerate((a,b)):
        box(x,w,(3.246+.122)*.5,.361,.389,3.124,TILE)
        box(x,w,.213,.405,.428,.182,'#555858')
        if k==0:box(a,(w+y)*.5,1.684,.192,w-y-.392,3.124,'#C8C8C0')
        box(x,(w+y)*.5,3.172,.351,w-y+.145,.148,'cream')
    # A shallow step closes the gap to the sloping concrete approach.
    box(115.114,162.424,.054,3.586,.348,.05,'trainingStone')
    for i in (0,1):
        x=118.036+1.993*i
        box(x,y+.073,2.026,.838,.156,.802,'inset')
        for j in (-1,1):
            box(x+j*.19,y+.163,2.028,.352,.043,.713,'glass3')
            box(x+j*.38,y+.181,2.028,.031,.047,.737,'silver')
            box(x,y+.178,2.027+j*.36,.766,.044,.027,'silver')
        box(x,y+.174,2.028,.031,.045,.731,'silver')
        box(x,y+.14,1.606,.877,.312,.048,'trainingStone')
    for x in (117.055,120.953,123.754):
        box(x,y+.106,1.746,.32,.222,2.986,TILE)
    for x in (121.178,123.941):
        cyl(x,159.982,1.841,.045,3.666,'#ADAFB3',12)
        for z in (.427,1.682,2.92):
            cyl(x,159.982,z,.056,.051,'metal',12)
            box(x,159.808,z,.057,.267,.058,'steel')
        beam((x,159.982,3.584),(x,159.66,3.682),.048,'#ADAFB3')
    # Single light under the tiled overhang.
    box(115.13,160.942,3.21,.774,.184,.072,'steel')
    box(115.13,160.942,3.163,.651,.116,.022,'frost')
    flush()
def posts():
    group('时新楼候选｜林下双向杆及废物箱','校园设施',
          {'说明':'按 43_f 与 43_r 白色杆的位置与轮廓估计。灯罩功能待核。'})
    for x,y in SPURS:
        cyl(x,y,.088,.183,.176,'granite',12)
        cyl(x,y,1.644,.077,3.104,'#D7D9D8',14,.049)
        cyl(x,y,3.213,.089,.047,'silver',14)
        for j in (-1,1):
            beam((x,y,3.096),(x,y+j*.343,3.096),.033,'#E3E6E5',10)
            cyl(x,y+j*.302,3.026,.059,.149,'#E5E5DE',10)
            cyl(x,y+j*.302,2.917,.137,.087,'silver',12,.078)
            sphere(x,y+j*.302,2.875,.117,.117,.067,'frost',12)
        for d in (-1,1):
            cyl(x+.115*d,y,.184,.015,.026,'steel',8)
    x,y=105.658,169.292
    for d in (-1,1):
        cyl(x+.184*d,y,.082,.058,.107,'#303838',10)
    box(x,y,.457,.551,.597,.649,'#3E7864')
    for s in (-1,1):
        box(x+s*.274,y,.473,.017,.514,.58,'#4A8667')
        box(x,y+s*.295,.735,.511,.05,.072,'#23594A')
    box(x,y,.811,.61,.643,.066,'#327C61')
    box(x,y,.849,.34,.151,.026,'#245948')
    flush()
