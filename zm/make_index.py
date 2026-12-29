"""a page to look through everything that was pulled: pulled/index.html"""
import os,glob,html
D='R:/GameDev/SuperMetroidRebirth/pulled/'; H=['<!doctype html><meta charset=utf-8><title>Pulled art and music</title><style>body{background:#181820;color:#eee;font:15px sans-serif;margin:20px}a{color:#8cf}img{height:120px;margin:3px;background:#2c2c40;image-rendering:pixelated}audio{width:420px;vertical-align:middle}summary{font-size:19px;margin:8px 0;cursor:pointer}h1{margin-top:36px}</style>']
g=lambda p:[os.path.relpath(f,D).replace('\\','/') for f in sorted(glob.glob(D+p))]
pic=lambda f:f'<a href="{f}" title="{f}"><img loading=lazy src="{f}"></a>'
for n,t in (('zero_mission','Metroid: Zero Mission'),('fusion','Metroid Fusion')):
    H.append(f'<h1>{t}</h1><details open><summary>Music</summary>'+''.join(f'<div><audio controls preload=none src="{f}"></audio> {html.escape(os.path.basename(f)[:-4])}</div>' for f in g(n+'/music/*.wav'))+'</details>')
    H.append('<details><summary>Samus, one sheet for each suit</summary>'+''.join(f'<a href="{f}">{os.path.basename(f)[:-4]}</a><br>' for f in g(n+'/samus/_sheets/*.png'))+'</details>')
    H.append('<details><summary>Enemies, bosses and objects</summary>'+''.join(pic(f) for f in g(n+'/sprites/_sheets/*.png'))+'</details>')
    for d,q,t2 in (('scenes','/*/*.png','Title, menus, maps, cutscenes, endings, galleries'),('sa_x','/_sheets/*.png','The SA-X'),('scene_figures','/_sheets/*.png','Moving figures of the menus and cutscenes'),('shots','/_sheets/*.png','Beams, missiles, bombs'),('effects','/_sheets/*.png','Explosions, splashes, speed booster, shinespark, screw attack'),('arm_cannon','/_sheets/*.png','Arm cannon'),('hud','/*.png','Energy, missiles and the other counters'),('backgrounds','/*.png','Far backgrounds'),('front_layers','/*.*','Front layers'),('moving_tiles','/**/*.gif','Moving tiles'),('tilesets','/*.*','All blocks, one sheet for each tileset (gif = glowing)'),('leftovers','/*.png','Hatches, letters, texts in other languages, small leftovers'),('nes_metroid','/*.png','The first Metroid (1986), hidden inside'),('palettes','/**/*.png','Colour lists'),('rooms_test','/*.png','Rooms: test rooms of the makers'),('unused_layers','/*.png','Layers no room uses'),('rooms_full','/*/*.png','Rooms with their far background')):
        l=[os.path.relpath(f,D).replace('\\','/') for f in sorted(glob.glob(D+n+'/'+d+q,recursive=True))]
        if l: H.append(f'<details><summary>{t2} ({len(l)})</summary>'+''.join(pic(f) for f in l)+'</details>')
    for a in g(n+'/rooms/*'): H.append(f'<details><summary>Rooms: {os.path.basename(a)}</summary>'+''.join(pic(f) for f in g(a+'/*.png'))+'</details>')
    l=g(n+'/instruments/*.wav')
    if l: H.append(f'<details><summary>Single instruments and voices ({len(l)})</summary>'+''.join(f'<div><audio controls preload=none src="{f}"></audio> {os.path.basename(f)[:-4]}</div>' for f in l)+'</details>')
    H.append('<details><summary>Sound effects</summary>'+''.join(f'<div><audio controls preload=none src="{f}"></audio> {os.path.basename(f)[:-4]}</div>' for f in g(n+'/sounds/*.wav'))+'</details>')
open(D+'index.html','w',encoding='utf8').write('\n'.join(H))
