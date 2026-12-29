"""Every movement, keyed at 15 frames a second on one skeleton. Writes anims.fbx and anims.json (clip ranges)."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np; from mathutils import Matrix, Vector, Quaternion
import figure as F, characters as C
S = math.sin; COS = math.cos; TAU = math.tau
def sm(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def up(x): return max(0.0, x)
# a pose: bone -> (forward, outward, twist) in degrees; '*' names set both sides; 'pos' = hips offset in metres (x left, y forward, z up)
def P(*ds, **k):
    d = {}
    for q in ds + (k,):
        for a, b in q.items():
            if a.endswith('_'): d[a[:-1] + '.L'] = b; d[a[:-1] + '.R'] = b
            else: d[a.replace('_L', '.L').replace('_R', '.R')] = b
    return d
def add(a, b):
    d = dict(a)
    for k, v in b.items(): d[k] = tuple(x + y for x, y in zip(d.get(k, (0, 0, 0)), v))
    return d
ARMS = P(UpperArm_=(2, 4, 0), Forearm_=(12, 0, 0), Hand_=(6, 0, 0))
def breathe(t, k=1.0): b = S(TAU * t); return P(Spine=(.6 * b * k, 0, 0), Chest=(-1.0 * b * k, 0, 0), Head=(.5 * b * k, 0, 0), UpperArm_=(0, 1.0 * b * k, 0))
clips = []
def clip(name, frames, loop=True):
    def d(f): clips.append((name, frames, loop, f)); return f
    return d
@clip('idle', 45)
def _(t): return add(add(ARMS, breathe(t)), P(Hips=(0, 0, 2.0 * S(TAU * t)), Head=(2, 0, 3 * S(TAU * t + 1)), pos=(.010 * S(TAU * t), 0, -.004)))
@clip('idle_tired', 60)
def _(t): return add(add(ARMS, breathe(t, 1.6)), P(Spine=(6, 0, 0), Chest=(9, 0, 0), Neck=(8, 0, 0), Head=(9 + 2 * S(TAU * t), 3, 0), UpperArm_=(6, 0, 0), pos=(.014 * S(TAU * t), 0, -.008), Thigh_=(3, 0, 0), Shin_=(-6, 0, 0)))
@clip('still', 60)
def _(t):
    # almost nothing moves, then the head twitches
    j = 1 if .62 < t < .66 or .70 < t < .72 else 0; return P(UpperArm_=(0, 2, 0), Forearm_=(3, 0, 0), Head=(4 + 3 * j, 10 + 9 * j, 5 * j), Neck=(3, 4, 0), Chest=(.4 * S(TAU * t), 0, 0))
@clip('idle_kid', 45)
def _(t): return add(add(ARMS, breathe(t)), P(Hips=(0, 0, 7 * S(TAU * t)), Spine=(0, 0, 5 * S(TAU * t)), Head=(0, 4 * S(TAU * t + .8), -8 * S(TAU * t)), UpperArm_=(4 * S(TAU * t), 3, 0), pos=(.012 * S(TAU * t), 0, -.004)))
def walkpose(t, stride, knee, arm, bob, lean, sway=1.0, elbow=14):
    p = TAU * t; d = {}
    for s, o in (('L', 0), ('R', math.pi)):
        a = S(p + o); sw = up(COS(p + o + .35)); d['Thigh.' + s] = (stride * a + lean * .3 + 2, 0, 0); d['Shin.' + s] = (-(6 + knee * sw ** 1.4 + 5 * up(-S(p + o)) ), 0, 0); d['Foot.' + s] = (-stride * a * .35 + 10 * sw - 14 * up(-S(p + o + .4)) + 4, 0, 0); d['UpperArm.' + s] = (-arm * a + 3, 4 * sway, 0); d['Forearm.' + s] = (elbow + arm * .5 * up(-a), 0, 0); d['Hand.' + s] = (5, 0, 0)
    return add(d, P(Hips=(lean * .4, 2.2 * sway * COS(p), 6 * sway * S(p)), Spine=(lean * .4, -1.6 * sway * COS(p), -5 * sway * S(p)), Chest=(lean * .3, 0, -6 * sway * S(p)), Head=(-lean * .6, 0, 4 * sway * S(p)), pos=(.012 * sway * COS(p), 0, -.022 + bob * COS(2 * p))))
@clip('walk', 16)
def _(t): return walkpose(t, 24, 44, 20, .016, 3)
@clip('walk_tired', 20)
def _(t): return add(walkpose(t, 18, 32, 10, .012, 5, .8, 8), P(Neck=(8, 0, 0), Head=(8, 0, 0), Chest=(6, 0, 0)))
@clip('walk_kid', 13)
def _(t): return walkpose(t, 27, 50, 26, .020, 2, 1.4, 20)
@clip('walk_creep', 26)
def _(t): return add(walkpose(t, 17, 24, 2, .008, 0, .5, 4), P(Head=(6, 12, 0), Neck=(4, 0, 0)))
@clip('run', 10)
def _(t): return walkpose(t, 40, 86, 46, .034, 12, 1.0, 78)
@clip('sleepwalk', 26)
def _(t): return add(walkpose(t, 15, 22, 5, .010, 2, .6, 6), P(Neck=(14, 0, 0), Head=(20, 6 * S(TAU * t), 0), Chest=(5, 0, 0)))
@clip('search', 20)
def _(t): return add(walkpose(t, 18, 36, 6, .012, 6), P(UpperArm_R=(48, 4, 0), Forearm_R=(34, 0, 0), Head=(-3, 0, 16 * S(TAU * t)), Chest=(0, 0, 8 * S(TAU * t))))
SIT = P(Thigh_=(86, 5, 0), Shin_=(-84, 0, 0), Foot_=(2, 0, 0), pos=(0, 0, -.42), Spine=(2, 0, 0))
@clip('sit', 60)
def _(t): return add(add(SIT, breathe(t)), P(UpperArm_=(28, 5, 0), Forearm_=(48, 0, 0), Hand_=(-8, 0, 0), Neck=(4, 0, 0), Head=(3 + 2 * S(TAU * t), 0, 4 * S(TAU * t))))
@clip('sit_eat', 45)
def _(t):
    k = sm(t / .25) * (1 - sm((t - .45) / .25)); return add(add(SIT, breathe(t)), P(Spine=(6, 0, 0), UpperArm_L=(30, 8, 0), Forearm_L=(58, 0, 0), UpperArm_R=(34 + 14 * k, 8, 0), Forearm_R=(58 + 62 * k, 0, 0), Hand_R=(10 + 20 * k, 0, 0), Neck=(8, 0, 0), Head=(10 - 5 * k, 0, 0)))
@clip('sit_slump', 60)
def _(t): return add(add(SIT, breathe(t, 1.6)), P(Hips=(-8, 0, 0), Spine=(12, 0, 0), Chest=(12, 0, 0), Neck=(14, 0, 0), Head=(18, 4, 0), UpperArm_=(14, 4, 0), Forearm_=(44, 0, 0)))
@clip('sit_paper', 60)
def _(t): return add(add(SIT, breathe(t)), P(UpperArm_=(46, 8, 0), Forearm_=(56, 0, 0), Hand_=(10, 0, 0), Neck=(8, 0, 0), Head=(10, 0, 5 * S(TAU * t))))
@clip('sit_still', 60)
def _(t): return add(SIT, P(UpperArm_=(22, 3, 0), Forearm_=(58, 0, 0), Head=(4, 8 if t < .8 else 14, 0), Chest=(.5 * S(TAU * t), 0, 0)))
@clip('drive', 45)
def _(t): w = S(TAU * t); return add(add(SIT, breathe(t)), P(Hips=(-6, 0, 0), UpperArm_L=(52 + 4 * w, 6, 0), UpperArm_R=(52 - 4 * w, 6, 0), Forearm_=(38, 0, 0), Head=(4, 0, 3 * w)))
@clip('pray', 60)
def _(t): return add(add(SIT, breathe(t)), P(Spine=(14, 0, 0), Chest=(10, 0, 0), Neck=(16, 0, 0), Head=(18, 0, 0), UpperArm_=(44, -6, 0), Forearm_=(74, 0, 0)))
FLOOR = P(pos=(0, .0, -.80), Hips=(-6, 0, 0), Spine=(10, 0, 0), Chest=(8, 0, 0), Thigh_L=(78, 34, 0), Thigh_R=(78, 34, 0), Shin_=(-112, 0, 0), Foot_=(-20, 0, 0))
@clip('floor_play', 45)
def _(t): a = S(TAU * t); return add(add(FLOOR, breathe(t)), P(UpperArm_L=(34 + 5 * a, 2, 0), Forearm_L=(44, 0, 0), UpperArm_R=(36 - 8 * a, 2, 6 * a), Forearm_R=(42 + 12 * a, 0, 0), Neck=(12, 0, 0), Head=(16, 0, 8 * a)))
@clip('floor_hug', 60)
def _(t): return add(add(FLOOR, breathe(t, 1.4)), P(Thigh_=(26, -26, 0), Shin_=(-14, 0, 0), UpperArm_=(62, -10, 0), Forearm_=(84, 0, 0), Neck=(16, 0, 0), Head=(16, 0, 0), Chest=(10, 0, 0), pos=(.02 * S(TAU * t), 0, 0)))
LIE = P(Hips=(-88, 0, 0), pos=(0, 0, -.78), Thigh_=(2, 4, 0), Shin_=(-4, 0, 0), Foot_=(-24, 0, 0))
@clip('lie', 60)
def _(t): return add(add(LIE, breathe(t, 1.8)), P(UpperArm_=(14, 10, 0), Forearm_=(34, 0, 0), Head=(10, 0, 18)))
@clip('lie_dead', 30)
def _(t): return add(LIE, P(UpperArm_L=(4, 62, 0), Forearm_L=(48, 0, 0), UpperArm_R=(2, 18, 0), Forearm_R=(12, 0, 0), Head=(-4, 0, -46), Thigh_L=(14, 16, 0), Shin_L=(-36, 0, 0)))
@clip('lie_side', 60)
def _(t): return add(add(P(Hips=(0, 86, 0), pos=(0, 0, -.76)), breathe(t, 1.8)), P(Spine=(16, 0, 0), Chest=(12, 0, 0), Neck=(12, 0, 0), Head=(14, 0, 0), Thigh_=(74, 0, 0), Shin_=(-84, 0, 0), UpperArm_=(58, -4, 0), Forearm_=(96, 0, 0)))
@clip('talk', 60)
def _(t):
    a, b = S(TAU * t), S(TAU * 2 * t + 1); k = sm(t / .2) * (1 - sm((t - .5) / .25)); return add(add(ARMS, breathe(t)), P(Head=(3 + 5 * b, 3 * a, 5 * a), Neck=(2 * b, 0, 0), UpperArm_R=(10 + 20 * k, 6 * k, 0), Forearm_R=(20 + 52 * k + 9 * b * k, 0, 0), Hand_R=(-14 * k, 0, 0), UpperArm_L=(4, 0, 0), Forearm_L=(12 + 10 * k, 0, 0), Chest=(0, 0, 4 * a), pos=(.010 * a, 0, -.004)))
@clip('talk_stern', 60)
def _(t): b = S(TAU * 3 * t); k = 1 if .3 < t < .72 else 0; return add(add(P(UpperArm_L=(-8, 26, 0), Forearm_L=(88, 0, -50), UpperArm_R=(20 + 24 * k, 4, 0), Forearm_R=(40 + 22 * k + 9 * b * k, 0, 0)), breathe(t)), P(Head=(6 + 4 * b, 0, 3), Chest=(4, 0, 0)))
@clip('sit_talk', 60)
def _(t): b = S(TAU * 2 * t); k = sm(t / .2) * (1 - sm((t - .5) / .25)); return add(add(SIT, breathe(t)), P(UpperArm_L=(28, 5, 0), Forearm_L=(48, 0, 0), UpperArm_R=(30 + 10 * k, 8, 0), Forearm_R=(50 + 40 * k + 8 * b * k, 0, 0), Head=(4 + 5 * b, 3 * b, 5 * S(TAU * t)), Neck=(2, 0, 0)))
@clip('arms_folded', 60)
def _(t): return add(P(UpperArm_L=(34, -4, 0), Forearm_L=(86, 0, -52), UpperArm_R=(30, -4, 0), Forearm_R=(92, 0, 52), Head=(4, 0, 6 * S(TAU * t)), Chest=(-3, 0, 0), pos=(.012 * S(TAU * t), 0, -.004)), breathe(t))
@clip('rake', 24)
def _(t): a = COS(TAU * t); return add(P(Spine=(12, 0, 0), Chest=(8, 0, 10 * a), Hips=(4, 0, 6 * a), UpperArm_L=(44 + 14 * a, 4, 0), Forearm_L=(46 - 14 * a, 0, 0), UpperArm_R=(30 + 14 * a, 2, 0), Forearm_R=(64 - 16 * a, 0, 0), Neck=(8, 0, 0), Head=(10, 0, 0), Thigh_L=(16, 0, 0), Shin_L=(-14, 0, 0), Thigh_R=(-12, 0, 0), Shin_R=(-4, 0, 0), pos=(0, .015 * a, -.025)), {})
@clip('stir', 30)
def _(t): a, b = S(TAU * t), COS(TAU * t); return add(add(ARMS, breathe(t)), P(UpperArm_R=(36 + 5 * a, 6 + 5 * b, 0), Forearm_R=(56 + 5 * b, 0, 8 * a), UpperArm_L=(12, 18, 0), Forearm_L=(66, 0, -50), Neck=(8, 0, 0), Head=(12, 0, 0), Spine=(3, 0, 0)))
@clip('wash', 30)
def _(t): a, b = S(TAU * t), COS(TAU * 2 * t); return add(add(ARMS, breathe(t)), P(UpperArm_L=(38, 4, 0), Forearm_L=(48, 0, -14), UpperArm_R=(38 + 4 * a, 4, 0), Forearm_R=(50 + 8 * b, 0, 16 + 8 * a), Neck=(9, 0, 0), Head=(14, 0, 0), Spine=(6, 0, 0)))
@clip('smoke', 75)
def _(t): k = sm((t - .1) / .14) * (1 - sm((t - .42) / .14)); return add(add(ARMS, breathe(t)), P(UpperArm_R=(12 + 34 * k, 10, 0), Forearm_R=(60 + 66 * k, 0, 18 * k), Hand_R=(20 * k, 0, 0), UpperArm_L=(22, 0, 0), Forearm_L=(84, 0, 40), Head=(2 - 12 * sm((t - .56) / .1) * (1 - sm((t - .8) / .15)), 0, 6 * k), pos=(.014, 0, -.004)))
@clip('phone', 60)
def _(t): return add(add(ARMS, breathe(t)), P(UpperArm_R=(34, 18, 0), Forearm_R=(128, 0, 10), Hand_R=(10, 0, 0), Head=(6, -12, 4 * S(TAU * t)), UpperArm_L=(14, 8, 0), Forearm_L=(58, 0, -40)))
@clip('mop', 24)
def _(t): a = S(TAU * t); return P(Spine=(12, 0, 0), Chest=(8, 0, 14 * a), Hips=(4, 0, 6 * a), UpperArm_L=(48, 4 + 8 * a, 0), Forearm_L=(44, 0, 0), UpperArm_R=(28, 2 - 8 * a, 0), Forearm_R=(70, 0, 0), Neck=(8, 0, 0), Head=(10, 0, 0), Thigh_L=(12, 3, 0), Shin_L=(-10, 0, 0), Thigh_R=(-6, 3, 0), Shin_R=(-6, 0, 0), pos=(.02 * a, 0, -.02))
@clip('write', 40)
def _(t): a = S(TAU * 3 * t); return add(add(ARMS, breathe(t)), P(UpperArm_L=(30, 0, 0), Forearm_L=(74, 0, 36), UpperArm_R=(30, 0, 0), Forearm_R=(76 + 3 * a, 0, -6 + 5 * a), Neck=(10, 0, 0), Head=(16, 0, 0)))
@clip('point', 30)
def _(t): return add(add(ARMS, breathe(t)), P(UpperArm_R=(82, 4, 0), Forearm_R=(-6, 0, 0), Hand_R=(-4, 0, 0), Head=(2, 0, -4)))
@clip('reach', 30)
def _(t): return add(add(ARMS, breathe(t)), P(UpperArm_R=(66 + 4 * S(TAU * t), 2, 0), Forearm_R=(14, 0, 0), Hand_R=(-24, 0, 0), Spine=(6, 0, 0), Chest=(4, 0, 6)))
@clip('kneel', 60)
def _(t): return add(add(ARMS, breathe(t)), P(pos=(0, 0, -.40), Thigh_L=(84, 4, 0), Shin_L=(-88, 0, 0), Thigh_R=(4, 2, 0), Shin_R=(-92, 0, 0), Foot_R=(-40, 0, 0), Spine=(8, 0, 0), UpperArm_L=(30, 0, 0), Forearm_L=(48, 0, 0), UpperArm_R=(24, 2, 0), Forearm_R=(36, 0, 0), Neck=(8, 0, 0), Head=(8, 0, 0)))
@clip('hands_up', 45)
def _(t): return add(add(ARMS, breathe(t, 2)), P(UpperArm_=(150, 22, 0), Forearm_=(40, 0, 0), Head=(8, 0, 0)))
@clip('cower', 24)
def _(t): a = S(TAU * t); return P(pos=(.004 * a, 0, -.34), Thigh_=(84, 3, 0), Shin_=(-118, 0, 0), Foot_=(30, 0, 0), Spine=(24, 0, 0), Chest=(22, 0, 0), Neck=(20, 0, 0), Head=(24, 0, 3 * a), UpperArm_=(96, 6, 0), Forearm_=(112, 0, 0))
@clip('tackle', 14, False)
def _(t): k = sm(t); return P(pos=(0, .4 * k, .06 * S(math.pi * t) - .2 * k), Hips=(40 * k, 0, 0), Spine=(14 * k, 0, 0), Neck=(-26 * k, 0, 0), UpperArm_=(100 * k, 10, 0), Forearm_=(26, 0, 0), Thigh_L=(50 * (1 - k), 0, 0), Shin_L=(-60, 0, 0), Thigh_R=(-30 * k, 0, 0), Shin_R=(-30, 0, 0))
@clip('swing', 40)
def _(t): a = S(TAU * t); return add(add(SIT, P(Hips=(-16 * a, 0, 0))), P(UpperArm_=(68, 16, 0), Forearm_=(72, 0, 0), Thigh_=(4 + 10 * a, -3, 0), Shin_=(40 * a, 0, 0), Head=(6 + 8 * a, 0, 0)))
@clip('walk_blanket', 20)
def _(t): return add(walkpose(t, 15, 26, 0, .010, 8, .7), P(UpperArm_=(40, -6, 0), Forearm_=(100, 0, 0), Neck=(8, 0, 0), Head=(8, 0, 0)))
@clip('stare', 90)
def _(t): return add(P(UpperArm_=(0, 3, 0), Forearm_=(8, 0, 0)), P(Spine=(4, 0, 0), Neck=(12, 0, 0), Head=(16, 0, 0), Chest=(1.2 * S(TAU * t), 0, 0), pos=(.004 * S(TAU * t), 0, 0)))
@clip('hold_hands', 45)
def _(t): return add(add(ARMS, breathe(t)), P(UpperArm_L=(4, 22, 0), UpperArm_R=(4, 22, 0), Forearm_=(6, 0, 0), Neck=(14, 0, 0), Head=(14, 0, 0)))
@clip('type', 24)
def _(t): a = S(TAU * 3 * t); return add(add(SIT, breathe(t)), P(Spine=(8, 0, 0), UpperArm_=(34, 2, 0), Forearm_L=(62 + 4 * a, 0, 14), Forearm_R=(62 - 4 * a, 0, -14), Hand_=(-6, 0, 0), Neck=(6, 0, 0), Head=(8, 0, 3 * S(TAU * t))))

@clip('step_up', 24, False)   # one foot up on a low wall, then the weight, then the other foot; the story moves the ground
def _(t): a = sm(t / .34) * (1 - sm((t - .38) / .42)); b = sm((t - .46) / .22) * (1 - sm((t - .72) / .26)); return add(add(ARMS, breathe(t)), P(Thigh_L=(66 * a, 0, 0), Shin_L=(-74 * a, 0, 0), Foot_L=(10 * a, 0, 0), Thigh_R=(-14 * a * sm((t - .2) / .3) + 44 * b, 0, 0), Shin_R=(-66 * b, 0, 0), Hips=(4 * a, 0, 0), Spine=(5 + 10 * a, 0, 0), Neck=(6, 0, 0), Head=(10 - 6 * a, 0, 0), UpperArm_L=(-10 * a, 8 * a, 0), UpperArm_R=(20 * a, 10 * a, 0), Forearm_=(14, 0, 0)))
@clip('edge', 90)   # standing at the end of something, very still, looking out
def _(t): w = S(TAU * t); return add(add(ARMS, breathe(t, 1.8)), P(Hips=(0, 0, 1.2 * w), Spine=(3, 0, 0), Neck=(2, 0, 0), Head=(-3 + 1.5 * S(TAU * t + .7), 2, 0), UpperArm_=(2, 7 + 1.2 * w, 0), Forearm_=(7, 0, 0), pos=(.006 * w, 0, 0)))

UPB = ('Hips', 'Spine', 'Chest', 'Neck', 'Head')
def quat(b, v):
    f, o, w = v; side = b[-2:]
    if b in UPB: rx, ry = f, o
    else: rx = -f; ry = -o if side == '.L' else o; w = w if side == '.L' else -w
    if b.startswith('Foot'): rx = -f; ry = 0
    return (Matrix.Rotation(math.radians(w), 3, 'Z') @ Matrix.Rotation(math.radians(ry), 3, 'Y') @ Matrix.Rotation(math.radians(rx), 3, 'X'))
def apply(rig, pose, fr, hipz):
    for pb in rig.pose.bones:
        rest = pb.bone.matrix_local.to_3x3(); q = quat(pb.name, pose.get(pb.name, (0, 0, 0))); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (rest.inverted() @ q @ rest).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=fr)
        if pb.name == 'Hips': x, y, z = pose.get('pos', (0, 0, 0)); pb.location = rest.inverted() @ Vector((x, -y, z)); pb.keyframe_insert('location', frame=fr)
if __name__ == '__main__':
    F.clear(); o = dict(C.CAST['ray']); o['seed'] = 1; m, J, k = F.build(o); rig = F.armature(J, 'Rig'); body = F.mesh_object(m, 'Body', rig); sc = bpy.context.scene; sc.render.fps = 15; rig.animation_data_create(); rig.animation_data.action = bpy.data.actions.new('All'); fr = 0; info = []
    for name, n, loop, f in clips:
        for i in range(n + 1): apply(rig, f(i / n if not loop else (i % n) / n), fr + i, J['Hips'][2])
        info.append(dict(name=name, start=fr, end=fr + n, loop=loop)); fr += n + 4
    sc.frame_start = 0; sc.frame_end = fr; F.export(os.path.join(C.OUT, 'anims.fbx'), bake=True); json.dump(dict(fps=15, hips=J['Hips'][2], clips=info), open(os.path.join(C.OUT, 'anims.json'), 'w'), indent=1); print('CLIPS', len(info), 'frames', fr)
    if '--' in sys.argv:
        # contact sheet: two moments of each clip
        out = sys.argv[-1]; sel = [c for c in info]; me0 = body; mat = bpy.data.materials.new('p'); body.data.materials[0] = mat; mat.use_nodes = True; nt = mat.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(C.OUT, 'Skins', 'ray.png')); t.interpolation = 'Closest'; nt.links.new(t.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); cols = 16; dg = bpy.context.evaluated_depsgraph_get(); q = 0
        for c in sel:
            for u in (.25, .7):
                sc.frame_set(int(c['start'] + (c['end'] - c['start']) * u)); dg = bpy.context.evaluated_depsgraph_get(); mm = bpy.data.meshes.new_from_object(body.evaluated_get(dg)); ob = bpy.data.objects.new('s', mm); sc.collection.objects.link(ob); ob.location = ((q % cols) * 1.15, 0, -(q // cols) * 2.15); ob.rotation_euler = (0, 0, math.radians(-50)); q += 1
        body.hide_render = True; rows = (q + cols - 1) // cols; cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.type = 'ORTHO'; w_, h_ = cols * 1.15, rows * 2.15; cam.ortho_scale = max(w_, h_); co.location = ((cols - 1) * 1.15 / 2, -20, 1.0 - (rows - 1) * 2.15 / 2); co.rotation_euler = (math.radians(90), 0, 0)
        su = bpy.data.lights.new('s', 'SUN'); su.energy = 3; so = bpy.data.objects.new('s', su); so.rotation_euler = (.9, -.5, 0); sc.collection.objects.link(so); wo = bpy.data.worlds.new('w'); sc.world = wo; wo.use_nodes = True; wo.node_tree.nodes['Background'].inputs[0].default_value = (.4, .4, .42, 1); sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 1840; sc.render.resolution_y = int(1840 * h_ / w_); cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = w_; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
