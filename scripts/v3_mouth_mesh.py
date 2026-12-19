"""Original procedural mouth aperture mesh, compatible with v3_viseme_driver.
Local coordinates: X horizontal, Z vertical, front faces negative Y.
Place on character muzzle; scale and parent to head. No external assets.
"""
import bpy
import math

# width, height, upper/lower asymmetry, corner lift
PROFILES = {
    "X": (.22,.012,0,.035),
    "A": (.23,.009,0,.0),
    "B": (.27,.055,.1,.015),
    "C": (.25,.125,.05,.025),
    "D": (.22,.205,-.12,.0),
    "E": (.145,.14,0,.0),
    "F": (.085,.095,0,.0),
    "G": (.23,.038,-.35,.0),
    "H": (.19,.105,.35,.0),
}
def create_mouth(name, parent=None, location=(0,0,0), scale=1):
    n=48
    def coords(profile):
        w,h,a,lift=profile
        return [(0,.012,0)] + [
            (w*math.cos(t),0,h*math.sin(t)*(1+a*math.sin(t))+lift*abs(math.cos(t))**4)
            for t in (2*math.pi*i/n for i in range(n))]
    mesh=bpy.data.meshes.new(name+"Mesh")
    mesh.from_pydata(coords(PROFILES["X"]),[],[(0,1+i,1+(i+1)%n) for i in range(n)])
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent=parent
    obj.location=location
    obj.scale=(scale,)*3
    mat=bpy.data.materials.new(name+"Interior")
    mat.diffuse_color=(.055,.009,.018,1)
    mesh.materials.append(mat)
    obj.shape_key_add(name="Basis")
    for label,profile in PROFILES.items():
        key=obj.shape_key_add(name=label)
        for vertex,co in zip(key.data,coords(profile)):
            vertex.co=co
    return obj
