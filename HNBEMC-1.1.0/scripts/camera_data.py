"""Small numeric records used to compare the old and revised Blender cameras."""
def pose(ob):
    return {'相机':ob.name,'矩阵':[[round(float(x),7) for x in row]for row in ob.matrix_world],
        '镜头毫米':round(ob.data.lens,5),'传感器宽毫米':round(ob.data.sensor_width,5),
        '传感器高毫米':round(ob.data.sensor_height,5),'传感器适配':ob.data.sensor_fit,
        '类型':ob.data.type,'平移':[round(ob.data.shift_x,6),round(ob.data.shift_y,6)]}
def read(scene,all_shots=False):
    return [pose(o) for o in sorted(scene.objects,key=lambda obj:obj.name) if o.type=='CAMERA'
            and o.name.startswith('CAM_') and o.name[4:6].isdigit() and 1<=int(o.name[4:6])<=(14 if all_shots else 8)]

