"""Shared identifiers for the source tree, Blender scenes and release archive."""
import re

VERSION = '1.1.0'
PLATE_IDS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
if not re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}', VERSION):
    raise ValueError('工程版本应采用“主版本号.次版本号.修订号”格式')

NAME = f'HNBEMC-{VERSION}'
STEMS = {'white': '01_校园白模', 'detail': '02_建筑精修', 'final': NAME}
BLENDS = tuple(stem + '.blend' for stem in STEMS.values())
SCENE_NAME = f'湖南生物机电 · 东湖校区 · 实景精修 {VERSION}'
SCENE_NOTES = f'实景精修版 {VERSION} · 建筑展示用，尺寸含估算。X东 Y北 Z上。参考资料见项目 README.md'
