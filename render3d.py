import bpy, math, os, random
from mathutils import Vector
from math import sin, cos
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);return m
fur=mat('Ginger',(0.85,.28,.055));cream=mat('Cream',(1,.79,.48));dark=mat('Eyes',(.025,.018,.025));white=mat('White',(1,1,1));pink=mat('Pink',(.8,.22,.27));grass=mat('Grass',(.17,.46,.22));leaf=mat('Leaf',(.12,.35,.16));wood=mat('Wood',(.32,.16,.08))
def ball(name,p,s,m,parent=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=p);o=bpy.context.object;o.name=name;o.scale=s;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 if parent:o.parent=parent
 return o
root=bpy.data.objects.new('Cat rig',None);bpy.context.collection.objects.link(root)
ball('Body',(0,0,1.15),(.57,.43,.72),fur,root)
ball('Belly',(0,-.36,1.13),(.38,.13,.47),cream,root)
head=ball('Head',(0,0,2.05),(.69,.52,.59),fur,root)
for x in [-.43,.43]:
 bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.27,radius2=.035,depth=.62,location=(x,0,2.65));o=bpy.context.object;o.data.materials.append(fur);o.parent=root
for x in [-.25,.25]:
 ball('Eye white',(x,-.46,2.13),(.19,.11,.23),white,root);ball('Pupil',(x,-.55,2.13),(.105,.045,.15),dark,root);ball('Glint',(x-.035,-.59,2.19),(.035,.02,.04),white,root)
 ball('Muzzle',(x*.5,-.49,1.87),(.23,.15,.17),cream,root)
ball('Nose',(0,-.64,1.98),(.11,.07,.07),pink,root)
arms=[]
for x in [-.58,.58]:
 arms.append(ball('Arm',(x,0,1.25),(.19,.2,.46),fur,root))
 ball('Foot',(x*.55,-.12,.38),(.25,.33,.23),cream,root)
for k in range(8):
 ball('Tail',(0.46+k*.11,.32+k*.07,1.0+.065*k*k/2),(.15,.15,.18),fur,root)
bpy.ops.mesh.primitive_plane_add(size=200);bpy.context.object.data.materials.append(grass)
random.seed(7)
for i in range(22):
 x=random.uniform(-12,12);y=random.uniform(3,20)
 ball('Trunk',(x,y,1.2),(.22,.22,1.2),wood);ball('Crown',(x,y,2.7),(1,1,1.5),leaf)
for i in range(35):
 x=random.uniform(-8,8);y=random.uniform(-3,9);ball('Flower',(x,y,.13),(.13,.13,.12),pink if i%2 else cream)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(4,-8,3.4));cam=bpy.context.object;aim(cam,(0,0,1.5));bpy.context.scene.camera=cam;cam.data.lens=43
for loc,power,size in [(( -4,-5,7),1800,5),((4,1,6),2200,4)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,1))
scene=bpy.context.scene;scene.world.color=(.35,.35,.35);scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=True
scene.render.resolution_x=540;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.render.fps=24;scene.frame_start=1;scene.frame_end=96
for f in range(1,97,4):
 t=f/24;root.location=(.35*sin(t*2),0,.12*abs(sin(t*5)));root.rotation_euler.z=.12*sin(t*2);root.keyframe_insert('location',frame=f);root.keyframe_insert('rotation_euler',frame=f)
 for i,a in enumerate(arms):
  a.rotation_euler.y=.6*sin(t*5+i*math.pi);a.keyframe_insert('rotation_euler',frame=f)
 cam.location=(3.2+.7*cos(t*.6),-8,3.2);aim(cam,(0,0,1.5));cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
os.makedirs('preview3d',exist_ok=True);scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.abspath('preview3d/frame-');bpy.ops.render.render(animation=True)
