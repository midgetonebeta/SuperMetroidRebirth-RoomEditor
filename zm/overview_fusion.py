import glob,random
from PIL import Image,ImageDraw,ImageFont
D='R:/GameDev/SuperMetroidRebirth/pulled/fusion/'; S=[('Story, title and endings',[D+'scenes/'+x for x in ('title/together.png','story_sr388_fall/together.png','story_samus_flying/605684.png','story_ship_ai/658be0.png','story_infected/598190.png','story_doctors/5c9520.png','story_operation/5d4868.png','story_vaccine/together.png','story_fusion_suit/5def10.png','story_fusion_close_up/5f6018.png','story_close_up_red/6377f8.png','story_ship/together.png','story_cockpit/637db8.png','intro_pictures/57fca0.png','ending_picture_1/together.png','ending_picture_2/together.png','ending_samus_4/75e6fc.png','game_over/together.png','maps/main_deck.png','pause_backdrop/5748ac.png')],10,150),
('SA-X, Samus and enemies',[D+'sa_x/normal/'+x for x in ('29ac60_02.png','29af78_00.png','29b1d0_00.png','2b0d60_03.png','2a9a04_12.png')]+[D+'sa_x/monster_colours/2a9a04_18.png']+[max(glob.glob(D+f'sprites/{i}/*.png'),key=lambda f:Image.open(f).size[0]*Image.open(f).size[1]) for i in ('020','034','043','058','076','096','109','113','115','128','190','196','198','204')],10,110),
('Rooms with their backgrounds',[D+'rooms_full/'+x for x in ('sector_1/004.png','sector_1/000.png','sector_4/019.png','main_deck/069.png','main_deck/066.png')]+sorted(glob.glob(D+'rooms_full/sector_[2356]/01[0-4].png'))[::4],10,150),
('Blocks and backgrounds',sorted(glob.glob(D+'tilesets/*.png'))[12:92:9]+sorted(glob.glob(D+'backgrounds/*.png'))[4:78:7],10,110)]
W=1800; f=ImageFont.truetype('arial.ttf',26); H=20+sum(44+(len(l)+c-1)//c*(h+8) for _,l,c,h in S); o=Image.new('RGB',(W,H),(24,24,32)); d=ImageDraw.Draw(o); y=10
for t,l,c,h in S:
    d.text((12,y),t,fill='white',font=f); y+=40; w=(W-20)//c
    for i,p in enumerate(l):
        im=Image.open(p).convert('RGBA'); b=im.getbbox(); im=im.crop(b) if b else im
        if 'scenes' in p and im.height>170 and im.width==256 and 'ending_picture' not in p and 'maps' not in p and '5748ac' not in p and '5def10' not in p and '637db8' not in p: im=im.crop((0,0,240,160))
        k=min((w-8)/im.width,h/im.height); k=min(k,3) if k>1 else k; im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),0 if k>=1 else Image.LANCZOS); o.paste(im,(10+i%c*w+(w-im.width)//2,y+i//c*(h+8)+(h-im.height)//2),im)
    y+=(len(l)+c-1)//c*(h+8)+4
o.save('R:/GameDev/SuperMetroidRebirth/pulled/fusion_complete.png'); print(o.size)
