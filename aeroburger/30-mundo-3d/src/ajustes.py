import bpy,math
def mira(o,p):
    from mathutils import Vector; d=Vector(p)-o.location; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('-Z','Y')
def render(sc,W,N,umbral=.03):
    r=sc.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=W*16//9; r.resolution_percentage=100; r.image_settings.file_format='PNG'; r.threads_mode='FIXED'; r.threads=4; r.use_persistent_data=True; r.film_transparent=False
    c=sc.cycles; c.device='CPU'; c.samples=N; c.use_adaptive_sampling=True; c.adaptive_threshold=umbral; c.adaptive_min_samples=12; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.transmission_bounces=1; c.transparent_max_bounces=4; c.volume_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=5; c.sample_clamp_direct=0; c.blur_glossy=.6; c.use_light_tree=False
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0; sc.view_settings.gamma=1
def luz_dia(sc,sol,mundo,bomb,alt=17.,az=128.):
    """sol: fuerza; alt y az en grados (az 90 = desde el fondo, 180 = desde la izquierda)"""
    from mathutils import Vector
    s=bpy.data.objects['sol']; s.data.energy=sol*4*math.pi*math.pi*260**2; k=min(1,max(0,(alt-3)/25)); s.data.color=(1,.42+.38*k,.16+.46*k); e,a=math.radians(alt),math.radians(az); d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); s.location=d*260; s.rotation_mode='QUATERNION'; s.rotation_quaternion=(-d).to_track_quat('-Z','Y')
    b=sc.world.node_tree.nodes['Background']; b.inputs[0].default_value=(.30,.36,.52,1); b.inputs[1].default_value=mundo
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name.split('.')[0] in ('bombillos','aviso'): o.data.energy=o.data['e']*bomb
        if o.type=='LIGHT' and o.name.split('.')[0]=='relleno': o.data.energy=o.data['e']*(.35+.65*min(1,mundo*2))
    for n,f in (('bombillo',26.),('vidrio',2.4)):
        m=bpy.data.materials[n]; m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=f*bomb
    for q in bpy.data.materials['aviso'].node_tree.nodes:
        if q.type=='MATH': q.inputs[1].default_value=.25+3.2*bomb
