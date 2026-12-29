"""the 285 recorded instrument and voice sounds of Zero Mission -> pulled/zero_mission/instruments/*.wav"""
import wave,os
from zmrom import *
Z='R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/instruments/'; os.makedirs(Z,exist_ok=True); n=0; bad=[]
for p in DB:
    if not p.startswith('direct_sound') or 'us' not in DB[p]['addr']: continue
    a=addr(p); f=u32(a+4)//1024; k=u32(a+12)
    if not(1000<f<80000 and 0<k<=int(DB[p]['count'],16)): bad.append((p,f,k)); continue
    w=wave.open(Z+os.path.basename(p)[:-4]+'.wav','wb'); w.setparams((1,1,f,0,'NONE','')); w.writeframes(bytes((b+128)&255 for b in ROM[a+16:a+16+k])); w.close(); n+=1
print(n,'sounds',bad[:4])
