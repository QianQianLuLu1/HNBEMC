"""Metre-scale fibres, wear and backing of the football surface."""
from finishes import reset,noise,ramp,times,bump,plain

def surface():
    # The pitch in the 2025 aerial looks much paler than the two opposing
    # directions of the pile seen in the newer 2026 grandstand photograph.
    for key,lo,hi in (('field','#1B4D30','#42703F'),('fieldLight','#296426','#4A8433')):
        mat,node,sh,link,g=reset(key,lo,.844)
        mat['参照']='stand_bays.png、track.jpg。采用同一球场，色带节距和磨耗为近似值。'
        p=g.outputs['Position']
        fine=noise(node,link,p,-1204,-118,76.,2.9,.168)
        rough=noise(node,link,p,-1178,261,3.17,5.,.317)
        # Localised roughness and shallow nap, with no per-camera texture.
        v=node('VectorMath',-1417,-696)
        v.operation='MULTIPLY';v.inputs[1].default_value=(.43,1.,1.)
        link(p,v.inputs[0])
        marks=noise(node,link,v.outputs[0],-1103,-629,1.08,4.15,.199)
        colour=ramp(node,link,rough,-859,372,lo,hi,.28,.72)
        fibre=ramp(node,link,fine,-832,40,.47,1.49,.28,.72)
        tracks=ramp(node,link,marks,-765,-515,.66,1.164,.302,.652)
        pile=times(node,link,-413,357,colour,fibre,.894)
        link(times(node,link,-95,337,pile,tracks,.716),sh.inputs['Base Color'])
        link(ramp(node,link,fine,-436,-41,.714,.94),sh.inputs['Roughness'])
        sh.inputs['Specular IOR Level'].default_value=.187
        sh.inputs['Sheen Weight'].default_value=.074
        sh.inputs['Sheen Roughness'].default_value=.691
        bump(node,link,sh,fine,.008,.517)
    plain('pitchWhite','#D2D4BF','#F2F1E1',1.73,84.,.0064,.806)
