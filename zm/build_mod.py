"""Makes the mod zm-test from Antonio's own ROM: a Super Metroid lift, Zero Mission's Kraid room 6 and its ball launcher. py -3.12 build_mod.py"""
import json,os,sys
sys.path.insert(0,'R:/GameDev/SuperMetroidRebirth/zm')
from zmdraw import *; from zmsprite import frame
O='R:/GameDev/SuperMetroidRebirth/mods/zm-test/'
def w(p,s):
    os.makedirs(os.path.dirname(O+p) or O,exist_ok=True)
    open(O+p,'w',encoding='utf8',newline='\n').write(s if isinstance(s,str) else json.dumps(s,indent=1,ensure_ascii=False))
def png(p,im): os.makedirs(os.path.dirname(O+p),exist_ok=True); im.save(O+p)
r,t,big,cl,L=draw('kraid',6); X0,Y0,W,H=2,1,16,32
SL={0x11:[*range(16)],0x12:[*range(15,-1,-1)],0x13:[k//2 for k in range(16)],0x14:[8+k//2 for k in range(16)],0x15:[15-k//2 for k in range(16)],0x16:[7-k//2 for k in range(16)]}
AIR={0,0x17,0x1B}|set(range(0x80,0x8C))
lx,ly=[(x,y) for x,y,k in r['sprites'] if k==20][0]
solid={(lx-1,ly),(lx+1,ly),(lx-1,ly+1),(lx,ly+1),(lx+1,ly+1)}
shaft={(x,y) for x in (12,13) for y in (0,1,2)}        # way down for the lift, opened in the ceiling
tiles={}; rows=[]; key={}
def add(d):
    k=json.dumps(d)
    if k not in key: key[k]=chr(0xC0+len(key)); tiles[key[k]]=d
    return key[k]
pics={}
for y in range(Y0,Y0+H):
    row=''
    for x in range(X0,X0+W):
        c=cl[y][x]; im=big.crop((x*16,y*16,x*16+16,y*16+16)).convert('RGBA')
        if (x,y) in shaft: c=0; im=Image.new('RGBA',(16,16),(0,0,0,255))
        b=im.tobytes(); n=pics.setdefault(b,'tiles/zm_kraid/%d.png'%len(pics)); png(n,im)
        if (x,y) in solid: d={'kind':'solid','picture':n}
        elif 0x50<=c<=0x55 or 0x60<=c<=0x65: d={'kind':'block','picture':n,'block':'blocks/shot_block_permanent_break1x1.json'}
        elif c in SL: d={'kind':'slope','picture':n,'solid':SL[c],'share':192 if c<0x13 else 216,'holds':'middle'}
        elif c in AIR: d={'kind':'empty','picture':n}
        else: d={'kind':'solid','picture':n}
        row+=add(d)
    rows.append(row)
w('rooms/brinstar/zm_kraid_6.json',{'tile_size':16,'tiles':tiles,'rows':rows,'backdrop':'000000','graphics':'red_brinstar_kraid'})
px=lambda x,y:[(x-X0)*16,(y-Y0)*16]
v=lambda **k:{'otherwise':k}
w('rooms/brinstar/zm_kraid_6.room',{'area':'brinstar','map_cell':[50,2],'map_cells':[],'versions':v(layout_file='rooms/brinstar/zm_kraid_6.json',music='kraid_area' if 0 else 'red_brinstar',music_set='red_brinstar',screens=[2,2]),
 'player_in_view':[96,160],'view_above_while_rising':160,'things':{
 'Terrain':{'kind':'terrain','layout_file':'rooms/brinstar/zm_kraid_6.json'},
 'Lift':{'definition':'objects/elevator.json','at':[px(13,0)[0],px(0,8)[1]+2],'way_out':'ToZmLift','leads_to_room':'rooms/crateria/zm_lift.room','leads_to_exit':'ToZmKraid','begins_at':'AtZmKraidLift','arrives_at_y':24,'rests_on':px(12,8)+[32,16]},
 'Launcher':{'definition':'objects/zm_launcher.json','at':[px(lx,0)[0]+8,px(0,ly)[1]+8]}}})
a=json.load(open('R:/GameDev/SuperMetroidRebirth/source/Game/game/world/rooms/crateria/green_brinstar_elevator.room'))
a['map_cells']=[]; e=a['things']['Elevator']; e.update(way_out='ToZmKraid',leads_to_room='rooms/brinstar/zm_kraid_6.room',leads_to_exit='ToZmLift',begins_at='AtZmLift')
a['things']['Arriving']['at_entry']='ToZmKraid'; a['things']['InZmLift']={'kind':'entry_point','at':[200,138],'places_view':True,'view_at':[0,0]}
w('rooms/crateria/zm_lift.room',a)
for k in range(3): png(f'objects/zm_launcher/idle_{k}.png',frame(f'sMorphBallLauncherOam_Idle_Frame{k}',im=frame('sMorphBallLauncherPartOam_Back_Frame0')))
for k in range(5): png(f'objects/zm_launcher/launch_{k}.png',frame(f'sMorphBallLauncherOam_Launching_Frame{k}',im=frame('sMorphBallLauncherPartOam_Back_Frame0')))
st=lambda n,ks,u:{'steps':[{'picture':f'objects/zm_launcher/{n}_{k}.png','updates':u} for k in ks]}
w('objects/zm_launcher.json',{'scene':'res://engine/mods/scripted_object.tscn','code':'code/zm_launcher.luau','numbers':{'speed':7,'charge':32},'colliders':{'Body':{'left':-8,'top':-8,'width':16,'height':16}},'picture_offset':{'x':-32,'y':-16},
 'timelines':{'idle':{**st('idle',(0,1,2,1),8),'loops_to':0},'charging':st('launch',(0,1,2,3,4),6),'firing':st('launch',(4,),30)}})
w('code/zm_launcher.luau','''--!strict
-- Zero Mission's ball launcher: a bomb laid in it throws the ball straight up until something stops it.
local Launcher = {}

function Launcher.on_enter_room(self)
	self.wait = 0
	self.flying = false
	self:play("idle")
end

function Launcher.behave(self)
	local player = self:room():player()
	local x, y = self:position()
	local px, py = player:position()
	local inside = math.abs(px - x) <= 6 and math.abs(py - y) <= 8
	if self.flying then
		-- The ball is thrown until a ceiling has held it for three updates.
		self.held = if self.last and py >= self.last then self.held + 1 else 0
		if self.held >= 3 then
			self.flying = false
			player:set_velocity(0, 0)
			self:play("idle")
		else
			self.last = py
			player:set_velocity(0, -self:number("speed"))
		end
	elseif self.wait > 0 then
		self.wait -= 1
		if self.wait == 0 then
			if inside then
				self.flying = true
				self.last = nil
				self.held = 0
				self:play("firing")
				player:set_is_rising(true)
				player:set_velocity(0, -self:number("speed"))
			else
				self:play("idle")
			end
		end
	elseif inside and player:is_rising() then
		-- Only her own bomb lifts a ball lying in here.
		self.wait = self:number("charge")
		self:play("charging")
	end
end

return Launcher
''')
w('modes/zm_test.json',{'name':'Zero Mission test','description':'A lift down into one room of Zero Mission, with its ball launcher.','code':'code/zm_mode.luau'})
w('code/zm_mode.luau','''--!strict
local Mode = {}

function Mode.enter(self)
	self:write("heading", "ZERO MISSION TEST", 64, 48)
	self:write("a", "TAKE THE LIFT DOWN", 40, 88)
	self:write("b", "SHOOT THE BLOCKS AND ROLL IN", 16, 104)
	self:write("c", "LAY A BOMB IN THE LAUNCHER", 24, 120)
	self:write("go", "CONFIRM TO BEGIN", 64, 168)
	self:write("back", "CANCEL TO LEAVE", 64, 180)
end

function Mode.step(self)
	if self:pressed("cancel") then
		self:go_to_title()
	elseif self:pressed("confirm") then
		self:grant("morph_ball")
		self:grant("bombs")
		self:begin_game("rooms/crateria/zm_lift.room", "InZmLift")
	end
end

return Mode
''')
w('mod.json',{'id':'zm-test','name':'Zero Mission test','author':'Antonio','description':'One Zero Mission room and its ball launcher, reached by a lift. Private.','api':1})
import zipfile
with zipfile.ZipFile(O[:-1]+'.zip','w',zipfile.ZIP_DEFLATED) as z:
    for d,_,fs in os.walk(O):
        for f in fs: q=os.path.join(d,f); z.write(q,os.path.relpath(q,O))
print(len(pics),'pictures',len(tiles),'tiles',len(rows),'x',len(rows[0])); [print(x) for x in rows]
