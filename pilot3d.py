import bpy, math, os, random
from mathutils import Vector
from math import sin, cos
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);return m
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
tail_parts=[]
for x in [-.58,.58]:
 arms.append(ball('Arm',(x,0,1.25),(.19,.2,.46),fur,root))
 ball('Foot',(x*.55,-.12,.38),(.25,.33,.23),cream,root)
for k in range(8):
 tail_parts.append(ball('Tail',(0.46+k*.11,.32+k*.07,1.0+.065*k*k/2),(.15,.15,.18),fur,root))
bpy.ops.mesh.primitive_plane_add(size=200);bpy.context.object.data.materials.append(grass)
random.seed(7)
for i in range(22):
 x=random.uniform(-12,12);y=random.uniform(3,20)
 ball('Trunk',(x,y,1.2),(.22,.22,1.2),wood);ball('Crown',(x,y,2.7),(1,1,1.5),leaf)
for i in range(35):
 x=random.uniform(-8,8);y=random.uniform(-3,9);ball('Flower',(x,y,.13),(.13,.13,.12),pink if i%2 else cream)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(4,-8,3.4));cam=bpy.context.object;aim(cam,(0,0,1.5));bpy.context.scene.camera=cam;cam.data.lens=43
for loc,power,size in [(( -4,-5,7),520,5),((4,1,6),680,4)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,1))

blue=mat('Dragon blue',(.03,.48,.95)); gold=mat('Gold',(1,.65,.03))
# Fine procedural bump adds tactile fur/skin detail without heavy strand geometry.
def add_surface_detail(material, scale, strength, distance, roughness):
 nodes=material.node_tree.nodes; links=material.node_tree.links
 bsdf=nodes.get('Principled BSDF')
 if not bsdf:return
 bsdf.inputs['Roughness'].default_value=roughness
 noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale
 noise.inputs['Detail'].default_value=3.0;noise.inputs['Roughness'].default_value=.72
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength
 bump.inputs['Distance'].default_value=distance
 links.new(noise.outputs['Fac'],bump.inputs['Height'])
 links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
add_surface_detail(fur,38,.16,.022,.82)
add_surface_detail(blue,24,.10,.014,.68)
add_surface_detail(cream,30,.07,.012,.76)
dragon=bpy.data.objects.new('Dragon',None);bpy.context.collection.objects.link(dragon)
ball('Dragon body',(0,0,.85),(.48,.38,.58),blue,dragon)
dragon_head=ball('Dragon head',(0,0,1.65),(.55,.45,.48),blue,dragon)
for x in [-.23,.23]:
 ball('Dragon eye',(x,-.4,1.72),(.15,.09,.19),white,dragon)
 ball('Dragon pupil',(x,-.48,1.72),(.07,.04,.12),dark,dragon)
 ball('Wing',(x*2.4,.18,1.05),(.35,.12,.45),gold,dragon)

# Distinctive original dragon details: muzzle, nostrils, horns, plated belly and
# shaped wing membranes with visible spars (all procedural, no external assets).
ball('Dragon muzzle',(0,-.405,1.43),(.34,.18,.19),blue,dragon)
for x in [-.12,.12]:
 ball('Dragon nostril',(x,-.565,1.48),(.035,.018,.025),dark,dragon)
 bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=.13,radius2=.012,depth=.34,location=(x*2,-.01,2.13))
 horn=bpy.context.object;horn.name='Dragon horn';horn.data.materials.append(gold);horn.parent=dragon
ball('Dragon belly',(0,-.355,.83),(.34,.09,.39),gold,dragon)
for z in [.62,.82,1.02]:
 ball('Dragon belly scale',(0,-.445,z),(.25,.025,.055),cream,dragon)
for side in [-1,1]:
 verts=[(side*.30,.16,1.55),(side*.66,.17,1.95),(side*1.02,.17,1.72),(side*.94,.17,1.18),(side*.57,.16,.98)]
 mesh=bpy.data.meshes.new('Wing membrane mesh');mesh.from_pydata(verts,[],[(0,1,2,3,4)]);mesh.materials.append(gold)
 wing=bpy.data.objects.new('Dragon wing membrane',mesh);bpy.context.collection.objects.link(wing);wing.parent=dragon
 for a,b in [((side*.30,.13,1.55),(side*.66,.13,1.95)),((side*.30,.13,1.55),(side*1.02,.13,1.72)),((side*.30,.13,1.55),(side*.94,.13,1.18)),((side*.30,.13,1.55),(side*.57,.13,.98))]:
  cu=bpy.data.curves.new('Wing spar','CURVE');cu.dimensions='3D';cu.bevel_depth=.025;cu.bevel_resolution=3
  sp=cu.splines.new('POLY');sp.points.add(1);sp.points[0].co=(*a,1);sp.points[1].co=(*b,1)
  rib=bpy.data.objects.new('Wing spar',cu);bpy.context.collection.objects.link(rib);cu.materials.append(blue);rib.parent=dragon
 ball('Dragon foot',(side*.29,-.08,.30),(.20,.25,.16),blue,dragon)
# Give Milo a more recognisable face silhouette with cheek tufts, brow arcs,
# whisker roots and toe details rather than relying on a plain sphere face.
for side in [-1,1]:
 ball('Milo cheek tuft',(side*.48,-.39,1.82),(.18,.13,.13),cream,root)
 for zoff in [-.045,0,.045]:
  cu=bpy.data.curves.new('Milo whisker','CURVE');cu.dimensions='3D';cu.bevel_depth=.009;cu.bevel_resolution=2
  sp=cu.splines.new('POLY');sp.points.add(1)
  sp.points[0].co=(side*.34,-.56,1.87+zoff,1);sp.points[1].co=(side*.82,-.52,1.90+zoff*2,1)
  whisk=bpy.data.objects.new('Milo whisker',cu);bpy.context.collection.objects.link(whisk);cu.materials.append(cream);whisk.parent=root
 cu=bpy.data.curves.new('Milo expressive brow','CURVE');cu.dimensions='3D';cu.bevel_depth=.025;cu.bevel_resolution=3
 sp=cu.splines.new('POLY');sp.points.add(2)
 for idx,(xx,zz) in enumerate([(side*.42,2.39),(side*.25,2.43),(side*.10,2.39)]):sp.points[idx].co=(xx,-.49,zz,1)
 brow=bpy.data.objects.new('Milo expressive brow',cu);bpy.context.collection.objects.link(brow);cu.materials.append(fur);brow.parent=root
# Put the mouth meshes in front of the muzzle/head surfaces so they cannot be occluded.
# The cat's paired cream muzzle lobes reach y=-0.64; the dragon head reaches y=-0.45.
# Keep mouth geometry authored at a readable size; viseme values below scale it proportionally.
mouth=ball('Milo mouth',(0,-.705,1.78),(.145,.035,.085),dark,root)
# A small tongue gives the open mouth a readable lower edge instead of a featureless
# black oval. It is hidden at rest and revealed only by measured speech openings.
cat_tongue=ball('Milo tongue',(0,-.752,1.745),(.055,.012,.022),pink,root)
# The dragon muzzle projects to y=-0.585. Keep the mouth in front of that surface;
# the earlier y=-0.535 placement buried the mouth behind the muzzle.
dm=ball('Dragon mouth',(0,-.625,1.49),(.13,.035,.075),dark,dragon)
dragon_tongue=ball('Dragon tongue',(0,-.674,1.458),(.05,.012,.019),pink,dragon)
colors=[(1,.03,.06),(1,.35,.02),(1,.85,.02),(.04,.85,.2),(.04,.35,1),(.65,.06,1)]
arcs=[]
for j,c in enumerate(colors):
 curve=bpy.data.curves.new('Rainbow','CURVE');curve.dimensions='3D';curve.bevel_depth=.075;curve.bevel_resolution=3
 sp=curve.splines.new('POLY');sp.points.add(60)
 for i,p in enumerate(sp.points):
  a=math.pi*i/60;r=2.7-j*.16;p.co=(r*cos(a),2.8,1+r*sin(a),1)
 o=bpy.data.objects.new('Rainbow',curve);bpy.context.collection.objects.link(o);curve.materials.append(mat('Rainbow'+str(j),c));arcs.append(o)
for i in range(18):
 x=random.uniform(-6,6);y=random.uniform(1,6)
 ball('Candy mushroom stem',(x,y,.3),(.12,.12,.3),cream)
 ball('Candy mushroom cap',(x,y,.6),(.35,.35,.2),mat('Candy'+str(i),colors[i%6]))
scene=bpy.context.scene
# CPU Cycles exposes Principled materials, procedural surface detail and soft shadows
# while remaining compatible with standard free GitHub-hosted runners.
scene.render.engine='CYCLES'
scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED';scene.render.threads=2
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.20,.34,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.22
scene.view_settings.view_transform='Standard'
scene.view_settings.look='Medium High Contrast'
scene.view_settings.exposure=-0.55
scene.render.resolution_x=540;scene.render.resolution_y=960
scene.render.resolution_percentage=max(25,min(100,int(os.environ.get('PREVIEW_SCALE','100'))));scene.render.fps=24
scene.render.image_settings.file_format='PNG'
import json
shots=json.load(open('pilot_timing.json'))
lipsync_data=json.load(open('lipsync_frames.json')) if os.path.exists('lipsync_frames.json') else {}
eye_parts=[o for o in bpy.data.objects if o.name.startswith(('Eye white','Pupil','Glint','Dragon eye','Dragon pupil'))]
eye_base={o.name:o.scale.z for o in eye_parts}
frame=1
preview_frames=max(1,int(os.environ.get('PREVIEW_FRAMES','36')))
for j,shot in enumerate(shots):
 if frame > preview_frames: break
 n=min(shot['frames'], preview_frames-frame+1)
 for k in range(n):
  # Use the absolute scene clock so acting never snaps back to zero at a dialogue cut.
  t=(frame-1)/24
  beat=sin(t*4.2)
  root.location=(-.8+.16*sin(t*1.7),0,.035*abs(sin(t*5.4)))
  dragon.location=(.85+.11*sin(t*1.5+.7),.15,.045*abs(sin(t*4.6+.4)))
  root.rotation_euler.z=.10*sin(t*1.8);dragon.rotation_euler.z=-.10*sin(t*1.6);dragon.rotation_euler.y=.06*sin(t*2.1)
  # Dialogue-led acting: the speaker leans in and gestures; the listener turns
  # toward them and gives a smaller anticipatory reaction rather than idling.
  if shot['speaker']=='Milo':
   head.rotation_euler.y=.07+.10*max(0,beat)
   dragon_head.rotation_euler.y=-.04+.035*sin(t*2.2)
   for i,a in enumerate(arms): a.rotation_euler.y=(.42 if i==0 else -.16)+.20*sin(t*5+i*math.pi)
  else:
   dragon_head.rotation_euler.y=.08+.12*max(0,beat)
   head.rotation_euler.y=-.035+.035*sin(t*2.4)
   for i,a in enumerate(arms): a.rotation_euler.y=.08+.07*sin(t*3+i*math.pi)
  # A segmented tail wag gives both characters a secondary motion cue.
  for i,part in enumerate(tail_parts):
   part.rotation_euler.y=.10*sin(t*4.5-i*.34)*(1+i*.08)
  blink_phase=t%3.15
  blink=.08 if blink_phase<.11 else (.35 if blink_phase<.17 else 1.0)
  for eye in eye_parts: eye.scale.z=eye_base[eye.name]*blink
  # Never fake speech with a looping sine wave: animate only from measured Rhubarb cues.
  for speaker, obj in [('Milo', mouth), ('Pip', dm)]:
   cues=lipsync_data.get(speaker, [])
   cue=cues[frame-1] if frame-1 < len(cues) else {'width':1.0,'opening':0.025}
   active=(shot['speaker']==speaker)
   # Mouth objects are authored with speaker-specific dimensions. They sit in front
   # of the muzzle surfaces; this avoids the previous muzzle occlusion that made
   # correctly generated Rhubarb cues look like a thin line.
   # Use dimension multipliers, not near-zero absolute scales: the old values
   # collapsed the mouth to sub-pixel slits even for open Rhubarb visemes.
   # Keep a small visible resting mouth on the listener and scale speech opening
   # from the measured speaker-specific cue.
   # The original mesh was authored at scale (.12, .045, .05).
   # Keep those authored dimensions and apply viseme values as multipliers;
   # assigning cue values directly to Blender scale made mouths several times
   # larger than the muzzle and covered the characters' faces.
   # Preserve the actual object scales authored by ball(): Milo (.145,.035,.085),
   # Pip (.13,.035,.075). The previous values (.29,.04,.205) were not the
   # authored scales: replacing object.scale.z with base_height * opening
   # made most visemes far too shallow (and the resting mouth nearly invisible).
   # Use these true authored dimensions as the baseline for normalized cues.
   base_width, base_depth, base_height = ((.145, .035, .085) if speaker == 'Milo' else (.13, .035, .075))
   tongue = cat_tongue if speaker == 'Milo' else dragon_tongue
   if active:
    # ball() stores the authored dimensions in object.scale. Multiply those
    # dimensions by normalized viseme profiles; never replace them with the
    # normalized cue values, which would make the mouth oversized/flattened.
    obj.scale.x=base_width*cue['width']
    obj.scale.y=base_depth
    obj.scale.z=base_height*max(.12, cue['opening'])
    tongue.scale.z=.022*max(0.0, cue['opening'])
   else:
    # Listener keeps a subtle closed mouth and hides the tongue completely.
    obj.scale.x=base_width
    obj.scale.y=base_depth
    obj.scale.z=base_height*.12
    tongue.scale.z=.001
  for i,o in enumerate(arcs):o.hide_render=(j<2 or (j==2 and i>2))
  cam.location=(.25*sin(t*.7)+(.45 if j%2 else -.45),-9.0,3.15);aim(cam,(0,0,1.75 if j<3 else 2.05));cam.data.lens=38 if j<3 else 36
  scene.render.filepath=os.path.abspath('pilot_frames/%05d.png'%frame);bpy.ops.render.render(write_still=True);frame+=1
