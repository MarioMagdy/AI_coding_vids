"""The concept cut, shot by shot. Writes out/cairo.json for render.mjs and sound.py."""
import json, os
W = 13.0; D = "data/"; TOP = dict(y=56, size=40, c="#ffd12b", pill=1); BIG = dict(size=62)
def T(t, s, end=None, **k): return dict(t=t, s=s, **({"end": end} if end else {}), **k)
shots = [
 dict(name="01_hamada", data=D+"e_32.json", only=[1], t0=0.2, dur=3.0, fov=32, cam=dict(follow=1, pos=[2.3,-.75,.75], at=[0,-.05,.42]), text=[T(.5,"THIS IS HAMADA.")], steps=.15, quiet=.7),
 dict(name="02_koshary", data=D+"e_32.json", only=[1], t0=1.0, dur=2.8, fov=40, clear=2.5, cam=dict(pos=[W-5.5,-2.6,1.7], at=[W+3,0,2.1], pos2=[W-1.9,-1.3,1.7], at2=[W+3,0,2.35]), text=[T(.4,"HAMADA WANTS KOSHARY.")], sfx=[["ding",.35,.5]], quiet=.5),
 dict(name="03_problem", data=D+"e_32.json", only=[1], t0=1.2, dur=3.2, fov=46, cam=dict(pos=[-3.3,-2.9,1.35], at=[4,-1.3,.95], pos2=[-3.1,-2.75,1.3], at2=[4,-1.2,.95]), text=[T(.6,"THERE IS ONE SMALL PROBLEM.")], sfx=[["microbus",1.5,.35]], quiet=2.2),
 dict(name="04_first", data=D+"e_32.json", only=[1], t0=3.3, dur=5.4, fov=38, speed=[[1.35,1],[1.6,.32],[9,1]], cam=dict(pos=[-1.5,4.4,1.25], at=[.75,-3.2,.95]), count=[1,1], text=[T(2.7,"AI LEARNS TO CROSS\nTHE STREET IN CAIRO",y=560,size=74)]),
 dict(name="05_flail", data=D+"wk_a.json", t0=0.05, dur=3.4, fov=36, cam=dict(pos=[5.0,.6,1.4], at=[-1.2,.35,.5]), text=[T(.1,"LESSON 1: WALKING",**TOP), T(1.9,"NATURAL TALENT.")], quiet=.4),
 dict(name="06_still", data=D+"wk_b.json", t0=0.6, dur=4.4, fov=36, cam=dict(pos=[5.0,.6,1.4], at=[-1.2,.35,.5], pos2=[4.2,.5,1.2], at2=[-1.2,.35,.5]), text=[T(.1,"AFTER 5 HOURS OF PRACTICE",**TOP), T(1.4,"HE DISCOVERED YOU CAN'T FALL OVER\nIF YOU NEVER MOVE.",y=626,size=46)], quiet=.4, music=.4),
 dict(name="07_march", data=D+"wk_d.json", t0=1.0, dur=4.6, fov=36, clear=0, cam=dict(pos=[8.4,-1.4,1.25], at=[0,0,.55]), text=[T(.1,"AFTER 3 DAYS OF PRACTICE",**TOP), T(2.2,"OKAY. NOW ADD CARS.")], steps=.8, quiet=.4),
 dict(name="08_scared", data=D+"r_fear.json", t0=0.2, dur=6.6, fov=40, speed=[[99,2.4]], cam=dict(pos=[6.6,-1.2,1.7], at=[-2.2,-1.2,.75]), count=[7001,7780], text=[T(.1,"RULE 1:  GETTING HIT = VERY BAD",x=800,**TOP), T(3.1,"HE LEARNED WHAT\nEVERY TOURIST LEARNS.",y=626,size=48)]),
 dict(name="09_cafe", data=D+"r_quit.json", t0=0.4, dur=7.4, fov=44, speed=[[99,3.1]], cam=dict(pos=[7.6,-3.4,2.3], at=[-3.5,-2.2,1.25]), count=[14100,15340], text=[T(.1,"RULE 2:  KOSHARY = HUGE REWARD",x=800,**TOP), T(3.0,"HE WENT TO THE CAFE.",end=5.2), T(5.3,"ALL 24 OF HIM.")]),
 dict(name="10_microbus", data=D+"p_10.json", t0=0.35, dur=7.0, fov=42, bonk=.75, bonkgap=9, speed=[[1.1,1],[3.6,.38],[9,1]], cam=dict(pos=[-2.3,10.2,2.0], at=[.9,-1.5,.9]), count=[16998,17022], text=[T(.1,"RULE 3:  NO STANDING ON THE PAVEMENT",x=800,**TOP), T(4.6,"ONE MICROBUS.",end=5.7), T(5.75,"21 HAMADAS.")]),
 dict(name="11_bus", data=D+"g_21.json", t0=12.9, dur=7.0, fov=42, bonk=.8, bonkgap=9, clear=3.2, speed=[[2.1,1],[3.2,.42],[9,1]], cam=dict(pos=[7.3,4.6,2.7], at=[10.5,-3.0,.75]), count=[92023,92023], text=[T(.3,"92,000 ATTEMPTS LATER...",end=2.0,y=626), T(5.0,"THE 357 TO RAMSES.")]),
 dict(name="12_cross", data=D+"g_22.json", t0=5.2, dur=4.4, fov=42, speed=[[99,1.35]], bonk=.8, cam=dict(pos=[W+.4,-7.5,3.6], at=[4.2,.6,.4], pos2=[W+2.2,-7.0,3.2], at2=[7,.6,.4]), count=[92024,92024], music=1.15),
 dict(name="13_arrive", data=D+"g_22.json", t0=11.6, dur=4.0, fov=40, clear=3.4, cam=dict(pos=[W+2.1,-5.2,1.35], at=[W-1.8,1.0,.6]), count=[92024,92024], music=1.15, steps=.7),
 dict(name="13b_koshary", data=D+"g_22.json", t0=15.6, dur=2.6, fov=44, clear=3.5, cam=dict(pos=[W-4.4,-3.6,2.0], at=[W+3,.1,1.7], pos2=[W-3.4,-3.0,1.9], at2=[W+3,.1,1.75]), text=[T(.15,"KOSHARY!",size=84,y=655)], sfx=[["tada",.1,.7]], music=1.15),
 dict(name="14_back", data=D+"g_22.json", only=[i for i in range(24) if i not in (0,19)], t0=16.0, dur=4.6, fov=40, dread=2.1, clear=0, noshop=1, cam=dict(pos=[W+3.7,-1.1,1.3], at=[W+.9,-.9,.72], pos2=[W+3.3,-1.1,1.2], at2=[W+.9,-.9,.72]), text=[T(1.9,"NOW HE HAS TO GO BACK.")], sfx=[["microbus",2.5,.6]], music=0, quiet=1.6),
]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out"); json.dump(shots, open(out + "/cairo.json", "w"), indent=1); print(len(shots), "shots", round(sum(s["dur"] for s in shots), 1), "s")
