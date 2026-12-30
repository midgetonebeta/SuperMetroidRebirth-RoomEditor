"""Brings the Menus tab setting back from an older copy of a project, and nothing else: rooms, doors and everything else stay as they are now.
    py -3.12 menus_restore.py three_games projects/older/three_games_1229_0320.json
Close the Room Editor first: an open editor page would save over it. The project file as it is now is copied to
projects/backup_MMDD_HHMM_before_menus_restore/ first. It stops, and changes nothing, when the project already has a different Menus setting.
It prints RESTORED only after reading the file back and finding the Menus setting in place and everything else the same.
--root DIR stands in for R:/GameDev/SuperMetroidRebirth/ (for tests)."""
import argparse,json,os,shutil,sys,time
ap=argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('older'); ap.add_argument('--root'); ap.add_argument('--port',type=int,default=8778); a=ap.parse_args()
ROOT=a.root.replace('\\','/').rstrip('/')+'/' if a.root else 'R:/GameDev/SuperMetroidRebirth/'; PRJ=ROOT+'editor/projects/'; F=PRJ+a.project+'.json'
def stop(t): print('STOPPED, nothing changed: '+t); sys.exit(1)
def has(m): return isinstance(m,dict) and any(m.get(k) for k in('parts','moves'))
def what(m): return ', '.join(sorted((m.get('parts') or {}).keys())+[f'moved {k}' for k in (m.get('moves') or {})]) or 'nothing'
import urllib.request
def editor_on(p):
    """True when the room editor answers on port p (another program on that port is no editor)"""
    o=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for u,k in ((f'http://127.0.0.1:{p}/hello',b'"room-editor"'),(f'http://127.0.0.1:{p}/',b'<title>Room editor</title>'),(f'http://127.0.0.1:{p}/',b'<title>Metroid Command Center</title>')):
        try:
            if k in o.open(u,timeout=1).read(400): return True
        except Exception: pass
    return False
for p in range(a.port,a.port+20):          # the editor takes the next free port when another program has 8778
    if editor_on(p): stop(f'the Room Editor is running (port {p}). Close its window, then run this again.')
if not os.path.exists(F): stop(f'{F} is not there.')
try: old=json.load(open(a.older,encoding='utf8'))
except (OSError,ValueError) as e: stop(f'could not read {a.older}: {e}')
now=json.load(open(F,encoding='utf8')); m=old.get('menus')
if not has(m): stop(f'{a.older} has no Menus setting to bring back.')
if has(now.get('menus')):
    if now['menus']==m: print(f'Nothing to do: {F} already has this Menus setting ({what(m)}).'); sys.exit(0)
    stop(f'{F} already has a different Menus setting ({what(now["menus"])}), the older copy has: {what(m)}. Put the one you want back by hand in the Menus tab.')
B=PRJ+time.strftime('backup_%m%d_%H%M_before_menus_restore/'); os.makedirs(B,exist_ok=True); shutil.copy2(F,B+a.project+'.json')
new={**now,'menus':m}; open(F+'.new','w',encoding='utf8').write(json.dumps(new,separators=(',',':'))); os.replace(F+'.new',F)       # written the way the editor writes it
back=json.load(open(F,encoding='utf8')); rest=lambda d:{k:v for k,v in d.items() if k!='menus'}
bad=[t for t,ok in(('the Menus setting is not the one of the older copy',back.get('menus')==m),('something else in the project changed',rest(back)==rest(now)),('the backup is not the same as the file before',json.load(open(B+a.project+'.json',encoding='utf8'))==now)) if not ok]
if bad: print('FAILED after writing: '+'; '.join(bad)+f'. The file as it was before is in {B}'); sys.exit(1)
print(f'RESTORED the Menus setting ({what(m)}) from {a.older} into {F}.\nRooms and everything else are as they were. The file before is in {B}')
