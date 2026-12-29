"""Everyone in Halbrook. blender --background --python ArtSource/characters.py [-- name name]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import bpy, numpy as np, math
from px import *; import figure as F
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'Assets/_Game/Art/Characters')
D = dict
ray = D(h=1.78, face='ray', hair='flat', haircol='#241c16', torso='flannel', collar='#2a4a2c', legcol='#2c2b2d', shoes='#26231f', flare=1.05, hem=.93)
mom = D(h=1.66, fem=True, face='mom', hair='curly', haircol='#4a2c1e', torso='dress', to=D(col='#b26a70'), sleeve=.55, waist=.76, dress=(.215, .215, '#a86068'), sock=('#c8c4b8', .62), shoes='#c0bcae', collar='#b87078')
dad = D(h=1.80, face='dad', hair='short', haircol='#2c1e16', torso='shirt', to=D(col='#4a5a74', belt='#1a1410'), collar='#4f607c', tuck=True, legcol='#3a3822', belt='#1a1410', shoes='#1c1814')
sarah = D(h=1.15, fem=True, face='sarah', hair='long', haircol='#3a2218', torso='dress', to=D(col='#96261f', collar='#d8d2c4', btn='#d8d2c4'), sleeve=.32, puff=.25, dress=(.33, .150, '#8e221c'), sock=('#cac6ba', .58), shoes='#241a16', collar='#d8d2c4', waist=.9, legthin=.95)
kessler = D(h=1.75, wide=.97, face='kessler', hair='short', haircol='#54341f', torso='shirt', to=D(col='#b8b4a6', tie='#16161c', pocket=1, belt='#141414'), collar='#c4c0b2', tuck=True, legcol='#1e2026', shoes='#121110')
tina = D(h=1.65, fem=True, face='tina', hair='bob', haircol='#1c1614', torso='blouse', to=D(col='#6c5278'), sleeve=.62, dress=(.285, .160, '#18171a'), collar='#785c84', shoes='#16120f')
muldoon = D(h=1.72, wide=1.08, face='muldoon', hair='balding', haircol='#8c8880', bald=True, torso='cardigan', to=D(col='#5c4228'), collar='#b8ac88', legcol='#2e3848', denim=True, shoes='#221c16', belly=.018)
jenkins = D(h=1.78, wide=1.05, face='jenkins', hair='flat', haircol='#141010', torso='shirt', to=D(col='#b8963a', tie='#141418', badge='#1a1a1a'), collar='#c09e42', tuck=True, legcol='#1c212e', shoes='#141210', belly=.012)
def v(b, **k): d = dict(b); to = dict(b.get('to', {})); to.update(k.pop('to', {})); d.update(k); d['to'] = to; return d
CAST = D(ray=ray, mom=mom, dad=dad, sarah=sarah, kessler=kessler, tina=tina, muldoon=muldoon, jenkins=jenkins,
    ray_work=v(ray, torso='shirt', to=D(col='#b4b0a2', tie='#16161c', belt='#1a1410'), collar='#c0bcae', tuck=True), ray_old=v(ray, h=1.75, haircol='#8a8880', wrinkle=.7, sat=.75, torso='jumpsuit', to=D(col='#a86a30'), collar='#a86a30', legcol='#a06428'), ray_pajama=v(ray, torso='pajama', to=D(col='#7484a0'), collar='#7c8ca8', legcol='#7080a0', shoes='#c0bcb0'),
    ray_jail=v(ray, torso='jumpsuit', to=D(col='#a86a30'), collar='#a86a30', legcol='#a06428'), ray_suit=v(ray, torso='suit', to=D(col='#34343c'), collar='#c0bcae', legcol='#30303a'), ray_blank=v(ray, fx='blank'), ray_smear=v(ray, fx='smear'), ray_stare=v(ray, fx='stare'),
    ray_kid=D(h=1.2, face='sarah', shave=True, hair='flat', haircol='#241c16', torso='pajama', to=D(col='#9cb0c4'), collar='#a8bccc', legcol='#98acc0', shoes='#c8c4b8', legthin=.85),
    mom_blank=v(mom, fx='blank'), dad_blank=v(dad, fx='blank'), sarah_blank=v(sarah, fx='blank'),
    muldoon_blanket=v(muldoon, torso='robe', to=D(col='#55555e'), collar='#5a5a64'),
    benny=D(h=1.74, face='dad', mirror=True, shave=True, gain=1.05, wx=.92, hair='short', haircol='#4a3020', hat='cap', hatcol='#2a4a7a', torso='tee', to=D(col='#8e2c26', print='QWIK'), sleeve=.42, legcol='#3a3a3c', legthin=.92, armthin=.9),
    abernathy=D(h=1.58, fem=True, face='mom', mirror=True, sat=.7, wrinkle=.9, tone=(1.02, 1.0, 1.0), my=1.06, hair='bun', haircol='#a8a8a4', torso='dress', to=D(col='#66748c'), collar='#c8c4b8', dress=(.21, .20, '#5a5a78'), shoes='#2a2420', waist=.92),
    abbott=D(h=1.64, fem=True, face='mom', mirror=True, wx=.94, hair='bob', haircol='#7a4a28', torso='blouse', to=D(col='#a8863a'), sleeve=.62, dress=(.25, .18, '#5c4032'), collar='#b08e42', shoes='#2a1e16'),
    ferris=D(h=1.76, face='kessler', mirror=True, shave=True, tone=(.94, .92, .92), hair='short', haircol='#2c2018', torso='shirt', to=D(col='#4c5c8a'), collar='#5464900'[:7], legcol='#28282e'),
    dorsey=D(h=1.74, wide=1.08, face='muldoon', mirror=True, tone=(.95, .92, .9), hair='short', haircol='#6a6864', hat='brim', hatcol='#4a3828', torso='suit', to=D(col='#5a4028', tie='#5a1c18'), collar='#c0b8a4', legcol='#3a382e', belly=.02),
    halloran=D(h=1.62, fem=True, face='tina', my=1.03, wrinkle=.5, tone=(1.08, 1.04, 1.02), hair='bun', haircol='#a08858', torso='dress', to=D(col='#486c60'), collar='#c8c4ac', dress=(.22, .20, '#3c564c'), shoes='#2a2420'),
    pastor=D(h=1.76, face='muldoon', sat=.85, hair='short', haircol='#a4a29c', torso='robe', to=D(col='#1c1c20'), collar='#d8d4c8', legcol='#1a1a1e', shoes='#121110'),
    rider_old=D(h=1.6, fem=True, face='sarah', wrinkle=1.0, sat=.6, my=1.1, wx=.9, hair='bun', haircol='#989894', torso='dress', to=D(col='#705680'), collar='#c0b8b4', dress=(.21, .19, '#42344e'), shoes='#221c1a'),
    rider_man=D(h=1.8, face='jenkins', shave=True, mirror=True, tone=(1.12, 1.1, 1.08), hair='flat', haircol='#141010', torso='shirt', to=D(col='#2c5238'), collar='#345e42', legcol='#38383e'),
    walker=D(h=1.74, face='kessler', wx=.93, tone=(1.0, 1.02, 1.04), hair='short', haircol='#6a4a2c', torso='shirt', to=D(col='#a8966c', pocket=0), collar='#b4a278', legcol='#56483a'),
    jogger=D(h=1.70, fem=True, face='tina', tone=(.95, .9, .86), hair='bob', haircol='#38200f', torso='tee', to=D(col='#a83e50'), sleeve=.32, legcol='#28284a', legthin=.82, shoes='#b8b4a8'),
    kid=D(h=1.25, face='sarah', mirror=True, shave=True, tone=(1.02, 1.0, .98), hair='flat', haircol='#8a6a2c', torso='tee', to=D(col='#2f6e9c'), sleeve=.4, legcol='#3a4660', denim=True, legthin=.85, shoes='#a8a498'),
    ruiz=D(h=1.78, wide=1.05, face='dad', mirror=True, tone=(.86, .80, .76), hair='short', haircol='#14100e', hat='brim', hatcol='#5a4830', torso='uniform', to=D(col='#75603e', tie='#2a2018'), collar='#7e6844', legcol='#4a3c28', belt='#141210', tuck=True),
    officer=D(h=1.82, wide=1.06, face='kessler', mirror=True, sat=.8, hair='short', haircol='#2c2018', hat='police', hatcol='#1a2234', torso='uniform', to=D(col='#232e46'), collar='#28344e', legcol='#1a2132', gloves='#141414', belt='#101010', tuck=True),
    man=D(h=1.93, wide=.90, face='kessler', sat=.18, tone=(.92, .95, .96), fx='man', hair='flat', haircol='#0c0a0a', torso='suit', to=D(col='#1a1a1d', tie='#0a0a0a', shirt='#8c8a84'), collar='#9a988f', legcol='#17171a', shoes='#080808', armk=1.20, legk=1.05, neck=1.75, head=.94, hand=1.25, waist=.85, armthin=.82, legthin=.85),
    woman=D(h=1.72, fem=True, face='mom', sat=.35, tone=(.9, .92, .92), fx='woman', hair='verylong', haircol='#1a100e', torso='dress', to=D(col='#4a1c20', btn='#1c0a0c'), dress=(.06, .24, '#3c161a'), collar='#4a1c20', armk=1.10, hand=1.12, neck=1.2, armthin=.72, shoes='#120c0c'),
    child=D(h=1.12, face='sarah', sat=.4, tone=(.98, 1.0, 1.04), fx='child', shave=True, hair='flat', haircol='#4a3422', torso='pajama', to=D(col='#8498b4'), collar='#90a4c0', legcol='#8094b0', shoes='#b8b4ac', legthin=.85),
    mannequin=D(h=1.75, face='dial', hair='none', bald=True, ears=False, nose=.2, torso='shirt', to=D(col='#b4b0a2', tie='#16161c'), collar='#c0bcae', tuck=True, legcol='#1a1b20', shoes='#101010'), mannequin_broken=D(h=1.75, face='dial', cracked=True, hair='none', bald=True, ears=False, nose=.2, torso='shirt', to=D(col='#b4b0a2', tie='#16161c'), collar='#c0bcae', tuck=True, legcol='#1a1b20', shoes='#101010'),
    judge=D(h=1.76, wide=1.05, face='muldoon', mirror=True, sat=.8, hair='balding', bald=True, haircol='#b0aea8', torso='robe', to=D(col='#141416'), collar='#c8c4b8', legcol='#141416'),
    prosecutor=D(h=1.72, fem=True, face='tina', tone=(1.04, 1.0, .98), my=1.02, hair='bun', haircol='#2c1c14', torso='suit', to=D(col='#38405a', tie='#38405a'), collar='#c0bcae', dress=(.27, .165, '#343c54'), shoes='#141210'),
    lawyer=D(h=1.77, face='dad', mirror=True, wrinkle=.4, hair='balding', bald=True, haircol='#4a3a2c', torso='suit', to=D(col='#4a443a', tie='#4a2018'), collar='#c0bcae', legcol='#443e36', belly=.02),
    bailiff=D(h=1.84, wide=1.1, face='jenkins', tone=(1.05, 1.02, 1), hair='flat', haircol='#141010', torso='uniform', to=D(col='#7a6c50'), collar='#84765a', legcol='#3a3428', belt='#101010', tuck=True),
    guard=D(h=1.82, wide=1.08, face='kessler', wrinkle=.3, hair='short', haircol='#4a3c30', hat='police', hatcol='#24262c', torso='uniform', to=D(col='#5a626a'), collar='#646c74', legcol='#24262c', belt='#101010', tuck=True),
    tina_old=v(tina, haircol='#6a6460', wrinkle=.9, torso='cardigan', to=D(col='#5a4460'), sleeve=1.0, collar='#c0b8b0', h=1.63), muldoon_old=v(muldoon, wrinkle=.8, haircol='#c0beb8'), ray_grown=v(ray, wrinkle=.35))
if __name__ == '__main__':
    pick = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(CAST); 
    for n in pick:
        if '/' in n: i, k = map(int, n.split('/')); pick = list(CAST)[i::k]; break
    for n in pick:
        o = CAST[n]; o.setdefault('seed', sum(map(ord, n)) % 97 + 1); F.clear(); m, J, k = F.build(o); rig = F.armature(J, 'Rig'); F.mesh_object(m, 'Body', rig); F.export(os.path.join(OUT, n + '.fbx'))
        for s, p in F.atlas(o).items(): save_png(os.path.join(OUT, 'Skins', n + s + '.png'), p.a[..., :3])
        print('CHAR', n, len(m.v), 'verts', sum(len(f) - 2 for f in m.f), 'tris', 'hips %.3f' % J['Hips'][2])
