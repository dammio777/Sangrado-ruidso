# Casa Amiga · «Santa Elena en miniatura»: un diorama 3D de la cabaña en hora dorada (Cycles).
# Isla flotante con la cabaña de madera (techo inclinado, ventana iluminada con repisas, puerta de vidrio, deck),
# guirnalda de bombillos, logo en un poste, camino de placas, bambú, pinos, montañas con neblina,
# flores silleteras al frente y Gordo dormido en el deck. Cámara con desenfoque tipo miniatura (tilt-shift).
# Uso:  python3.11 mundo.py salida_#### [w h muestras inicio fin paso]
#   salida_#### → PNG por cuadro.  Ej.: python3.11 mundo.py /tmp/f/m_#### 1080 1920 48 1 150 1
import bpy, math, os, sys, random
from mathutils import Vector, Euler

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(AQUI, '..', 'assets')
R = random.Random(7)
rad = math.radians

# ------------------------------------------------------------------ utilidades
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(nombre, color, rough=.6, emis=None, fuerza=0, trans=0, metal=0, sss=0):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = fuerza
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
    return m

def mat_ruido(nombre, c1, c2, escala=6, rough=.7, bump=.15, vetas=False):
    """Material con variación de color por ruido (madera, pasto, tierra)."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    if vetas: mp.inputs['Scale'].default_value = (escala * 6, escala * .6, escala * .6)
    else: mp.inputs['Scale'].default_value = (escala, escala, escala)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = .6
    cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], nz.inputs['Vector'])
    L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def caja(nombre, loc, dim, m, bevel=.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = nombre; o.scale = (dim[0] / 2, dim[1] / 2, dim[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new('bv', 'BEVEL'); mod.width = bevel; mod.segments = 2
    o.data.materials.append(m); suave(o)
    return o

def suave(o):
    for p in o.data.polygons: p.use_smooth = True

def esfera(loc, r, m, seg=24, esc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object; o.scale = esc; o.data.materials.append(m); suave(o); return o

def cilindro(loc, r, h, m, v=24, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.data.materials.append(m); suave(o); return o

def unir(objs, nombre):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = nombre; return objs[0]

# ------------------------------------------------------------------ escena
def construir():
    limpiar()
    sc = bpy.context.scene

    # ---------- materiales
    PASTO = mat_ruido('pasto', (.07, .17, .04), (.20, .34, .07), escala=3, rough=.9, bump=.3)
    TIERRA = mat_ruido('tierra', (.22, .12, .06), (.42, .26, .14), escala=4, rough=.95, bump=.4)
    ROCA = mat_ruido('roca', (.30, .27, .24), (.52, .48, .42), escala=5, rough=.9, bump=.5)
    MADERA = mat_ruido('madera', (.045, .014, .007), (.10, .035, .016), escala=3, rough=.55, bump=.25, vetas=True)
    MADERA2 = mat_ruido('madera_clara', (.26, .12, .05), (.44, .24, .11), escala=3, rough=.5, bump=.2, vetas=True)
    TECHO = mat('techo', (.08, .05, .04), rough=.45)
    MARCO = mat('marco', (.82, .78, .70), rough=.4)
    VIDRIO = bpy.data.materials.new('vidrio'); VIDRIO.use_nodes = True
    vn = VIDRIO.node_tree; vn.nodes.remove(vn.nodes['Principled BSDF'])
    tb = vn.nodes.new('ShaderNodeBsdfTransparent'); gl = vn.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .05
    mx = vn.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = .12
    vn.links.new(tb.outputs[0], mx.inputs[1]); vn.links.new(gl.outputs[0], mx.inputs[2]); vn.links.new(mx.outputs[0], vn.nodes['Material Output'].inputs['Surface'])
    LUZ_IN = mat('interior', (.95, .80, .62), emis=(1, .60, .30), fuerza=2.4)
    BOMB = mat('bombillo', (1, .8, .45), emis=(1, .55, .2), fuerza=9)
    CABLE = mat('cable', (.03, .02, .02), rough=.5)
    PLACA = mat_ruido('placa', (.50, .47, .42), (.68, .64, .58), escala=8, rough=.85, bump=.2)
    MATERA = mat('matera', (.62, .30, .18), rough=.7)
    HOJA = mat_ruido('hoja', (.10, .28, .08), (.25, .48, .14), escala=10, rough=.6, bump=.1)
    PINO = mat_ruido('pino', (.05, .17, .08), (.12, .30, .12), escala=6, rough=.8, bump=.3)
    BAMBU = mat('bambu', (.45, .55, .20), rough=.45)
    BAMBU_H = mat('bambu_hoja', (.30, .50, .12), rough=.6, sss=.2)
    MONTE = [mat('monte%d' % i, c, rough=.95) for i, c in enumerate([(.20, .32, .26), (.30, .40, .38), (.45, .52, .55)])]
    NIEBLA = bpy.data.materials.new('niebla'); NIEBLA.use_nodes = True
    nb = NIEBLA.node_tree; nb.nodes.remove(nb.nodes['Principled BSDF'])
    vol = nb.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = .9
    vol.inputs['Color'].default_value = (1, .93, .86, 1)
    nb.links.new(vol.outputs[0], nb.nodes['Material Output'].inputs['Volume'])
    PELO = mat('pelo_blanco', (.92, .90, .87), rough=.9, sss=.15)
    PELO_G = mat('pelo_gris', (.32, .31, .30), rough=.9)
    NARIZ = mat('nariz', (.03, .03, .03), rough=.3)
    COLS = [(.95, .45, .65), (.98, .62, .78), (.55, .60, .95), (.70, .55, .95), (.98, .80, .25), (.92, .22, .20), (1, .98, .95)]
    FLOR = [mat('flor%d' % i, c, rough=.5, sss=.25) for i, c in enumerate(COLS)]
    OBJ = [mat('obj%d' % i, c, rough=.5) for i, c in enumerate([(.95, .55, .13), (.50, .70, .64), (.90, .72, .75), (.95, .82, .44), (.55, .43, .34), (.37, .55, .38)])]

    # ---------- isla
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=7.2, depth=.5, location=(0, 0, -.25))
    isla = bpy.context.object; isla.data.materials.append(PASTO)
    bv = isla.modifiers.new('bv', 'BEVEL'); bv.width = .18; bv.segments = 4; suave(isla)
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=7.0, radius2=3.0, depth=3.2, location=(0, 0, -2.08))
    base = bpy.context.object; base.data.materials.append(TIERRA)
    dz = base.modifiers.new('dz', 'DISPLACE'); tx = bpy.data.textures.new('tz', 'CLOUDS'); tx.noise_scale = .9; dz.texture = tx; dz.strength = .5
    sd = base.modifiers.new('sd', 'SUBSURF'); sd.levels = 2; base.modifiers.move(1, 0); suave(base)
    # rocas en el borde
    for i in range(26):
        a = R.uniform(0, 2 * math.pi); r = R.uniform(6.6, 7.1)
        esfera((r * math.cos(a), r * math.sin(a), R.uniform(-.35, -.05)), R.uniform(.18, .38), ROCA, 12, (1, R.uniform(.7, 1.2), .7))

    # ---------- montañas al fondo (sobre la isla, detrás)
    for i, (x, y, s, h, m) in enumerate([(-3.5, 5.2, 2.6, 3.4, 0), (.6, 5.8, 3.2, 4.4, 0), (4.2, 5.0, 2.4, 3.0, 0),
                                         (-5.4, 6.0, 2.0, 2.4, 1), (2.6, 6.4, 2.2, 3.0, 1)]):
        bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=s, radius2=.08, depth=h, location=(x, y, h / 2 - .05))
        mo = bpy.context.object; mo.data.materials.append(MONTE[m])
        sd = mo.modifiers.new('sd', 'SUBSURF'); sd.levels = 2
        d = mo.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('tm%d' % i, 'CLOUDS'); t.noise_scale = .7; d.texture = t; d.strength = .45
        suave(mo)
    # neblina: losa de volumen baja entre las montañas

    if os.environ.get('MOTOR') == 'EEVEE':
        nbl = caja('neblina', (0, 5.0, .7), (15, 3.4, 1.4), NIEBLA, bevel=0)
        vol.inputs['Density'].default_value = .55
    # ---------- cabaña (origen en la esquina; frente mira a -Y)
    CX, CY = -.4, .9                                   # centro
    W, P, H1, H2 = 4.2, 2.6, 2.7, 2.2                  # ancho, fondo, alto atrás-izq (techo alto), alto derecha
    piezas = []
    # tablas horizontales en el frente, con hueco de ventana y puerta (se arma con bloques)
    def tablas(x0, x1, z0, z1, y, grosor=.08):
        z = z0
        while z < z1 - .01:
            h = min(.16, z1 - z)
            c = caja('tabla', ((x0 + x1) / 2, y, z + h / 2), (x1 - x0, grosor, h - .012), MADERA, bevel=.006)
            piezas.append(c); z += h
    fx0, fx1 = CX - W / 2, CX + W / 2; fy = CY - P / 2
    # ventana: x [fx0+.35, fx0+2.05], z [.75, 1.85]; puerta: x [fx0+2.45, fx0+3.35], z [.25, 2.05]
    wx0, wx1, wz0, wz1 = fx0 + .35, fx0 + 2.05, .75, 1.85
    dx0, dx1, dz0, dz1 = fx0 + 2.45, fx0 + 3.35, .25, 2.05
    tablas(fx0, fx1, .25, wz0, fy)                                   # bajo la ventana (y bajo puerta se recorta abajo)
    tablas(fx0, wx0, wz0, H2, fy); tablas(wx1, dx0, wz0, H2, fy); tablas(dx1, fx1, wz0, H2, fy)
    tablas(wx0, wx1, wz1, H2, fy); tablas(dx0, dx1, dz1, H2, fy)
    # muro superior hasta el techo inclinado (relleno macizo)
    bpy.ops.mesh.primitive_cube_add(); tri = bpy.context.object
    me = tri.data; import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in [(fx0, fy - .04, H2), (fx1, fy - .04, H2), (fx1, fy - .04, H2 + .02), (fx0, fy - .04, H1 + .02),
                                     (fx0, fy + P, H2), (fx1, fy + P, H2), (fx1, fy + P, H2 + .02), (fx0, fy + P, H1 + .02)]]
    bm.faces.new([vs[0], vs[1], vs[2], vs[3]]); bm.faces.new([vs[4], vs[7], vs[6], vs[5]])
    bm.faces.new([vs[0], vs[3], vs[7], vs[4]]); bm.faces.new([vs[1], vs[5], vs[6], vs[2]])
    bm.faces.new([vs[3], vs[2], vs[6], vs[7]]); bm.faces.new([vs[0], vs[4], vs[5], vs[1]])
    bm.to_mesh(me); bm.free(); tri.data.materials.append(MADERA)
    # costados y fondo macizos
    piezas.append(caja('lado_i', (fx0 + .04, CY, H2 / 2 + .12), (.08, P, H2 - .2), MADERA, .005))
    piezas.append(caja('lado_d', (fx1 - .04, CY, H2 / 2 + .12), (.08, P, H2 - .2), MADERA, .005))
    piezas.append(caja('fondo', (CX, fy + P - .04, H2 / 2 + .12), (W, .08, H2 - .2), MADERA, .005))
    for zz in [.4 + k * .16 for k in range(12)]:                     # vetas de tablas en los costados
        for xx in (fx0 - .005, fx1 + .005):
            piezas.append(caja('veta', (xx, CY, zz), (.012, P, .012), TECHO, 0))
    # interior iluminado (caja emisiva detrás de la ventana y la puerta)
    caja('luz_in', (CX, fy + .5, 1.2), (W - .3, .1, 2.0), LUZ_IN, 0)
    # repisas con objetos en la ventana
    for z in (1.08, 1.42):
        caja('repisa', ((wx0 + wx1) / 2, fy + .22, z), (wx1 - wx0, .22, .03), MADERA2, .004)
        x = wx0 + .06
        while x < wx1 - .1:
            w = R.uniform(.06, .14); h = R.uniform(.08, .26)
            if R.random() < .5: cilindro((x + w / 2, fy + .22, z + .015 + h / 2), w / 2, h, R.choice(OBJ), 16)
            else: caja('obj', (x + w / 2, fy + .22, z + .015 + h / 2), (w, .1, h), R.choice(OBJ), .008)
            x += w + R.uniform(.03, .07)
    # marcos y vidrios
    def marco(x0, x1, z0, z1, div):
        t = .06
        for (a, b, c, d) in [(x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0, z1), (x1 - t, x1, z0, z1)] + div:
            caja('marco', ((a + b) / 2, fy - .02, (c + d) / 2), (b - a, .1, d - c), MARCO, .006)
        caja('vidrio', ((x0 + x1) / 2, fy, (z0 + z1) / 2), (x1 - x0, .02, z1 - z0), VIDRIO, 0)
    marco(wx0, wx1, wz0, wz1, [((wx0 + wx1) / 2 - .025, (wx0 + wx1) / 2 + .025, wz0, wz1)])
    mx = (dx0 + dx1) / 2
    marco(dx0, dx1, dz0, dz1, [(mx - .025, mx + .025, dz0, dz1), (dx0, dx1, .85, .89), (dx0, dx1, 1.45, 1.49)])
    # techo inclinado con alero
    lt = math.hypot(W + .8, H1 - H2); ang = math.atan2(H1 - H2, W)
    caja('techo', (CX, CY - .15, (H1 + H2) / 2 + .1), (lt, P + 1.0, .09), TECHO, .01, rot=(0, ang, 0))
    caja('borde', (CX, fy - .64, (H1 + H2) / 2 + .03), (lt, .06, .14), MADERA, .01, rot=(0, ang, 0))
    # letrero
    caja('letrero', (fx0 + 1.2, fy - .08, 2.12), (1.1, .05, .26), MADERA2, .01)
    bpy.ops.object.text_add(location=(fx0 + 1.2, fy - .115, 2.08), rotation=(rad(90), 0, 0))
    tx = bpy.context.object; tx.data.body = 'CASA AMIGA'; tx.data.align_x = 'CENTER'; tx.data.size = .14; tx.data.extrude = .005
    tx.data.materials.append(mat('letra', (.18, .07, .03), rough=.6))
    # deck
    for k in range(9):
        caja('deck', (CX + .1, fy - .15 - k * .17, .2), (W + .6, .15, .06), MADERA2, .008)
    caja('deck_base', (CX + .1, fy - .83, .09), (W + .6, 1.5, .16), MADERA, .01)
    # matas en materas
    def mata(x, y, s=1):
        cilindro((x, y, .23 + .14 * s), .13 * s, .28 * s, MATERA, 20, r2=.17 * s)
        for k in range(9):
            a = k / 9 * 2 * math.pi; e = R.uniform(.5, 1)
            o = cilindro((x + math.cos(a) * .08 * s, y + math.sin(a) * .08 * s, .62 * s + .1), .025 * s, .5 * s * e, HOJA, 6, rot=(math.sin(a) * .5, -math.cos(a) * .5, 0), r2=.004)
    mata(fx0 + .15, fy - .25, 1); mata(fx1 - .1, fy - .3, 1.15); mata(dx0 - .2, fy - .22, .8)
    # guirnalda de bombillos (catenaria bajo el alero)
    pts = []
    for i in range(23):
        u = i / 22; x = fx0 - .2 + (W + .4) * u
        zt = H1 + (H2 - H1) * (u) - .05
        z = zt - .22 * math.sin(math.pi * ((u * 3) % 1))
        pts.append((x, fy - .6, z))
    cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .006
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    co = bpy.data.objects.new('cable', cu); sc.collection.objects.link(co); cu.materials.append(CABLE)
    for q in pts[1:-1]:
        esfera((q[0], q[1], q[2] - .05), .035, BOMB, 12, (1, 1, 1.3))
    # poste con el logo
    cilindro((fx0 - .9, fy - 1.25, .95), .045, 1.9, TECHO, 12)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.38, depth=.05, location=(fx0 - .9, fy - 1.3, 1.95), rotation=(rad(90), 0, 0))
    logo = bpy.context.object
    LG = bpy.data.materials.new('logo'); LG.use_nodes = True; n = LG.node_tree
    im = n.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(ASSETS, 'logo-circulo.png'))
    n.links.new(im.outputs['Color'], n.nodes['Principled BSDF'].inputs['Base Color']); n.nodes['Principled BSDF'].inputs['Roughness'].default_value = .5
    logo.data.materials.append(LG)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cylinder_project(direction='ALIGN_TO_OBJECT', scale_to_bounds=True); bpy.ops.object.mode_set(mode='OBJECT')
    # proyección frontal correcta del logo (UV plano desde la cara frontal)
    me = logo.data
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (.5 + v.x / .76, .5 + v.y / .76)

    # ---------- Gordo dormido en el deck (malamute estilizado)
    gx, gy, gz = fx0 + 2.0, fy - .55, .24
    cuerpo = esfera((gx, gy, gz + .17), .34, PELO, 32, (1.25, .78, .55))
    lomo = esfera((gx + .04, gy + .03, gz + .27), .30, PELO_G, 32, (1.12, .62, .30))
    cab = esfera((gx - .44, gy - .06, gz + .16), .19, PELO, 32, (1, .95, .82))
    masc = esfera((gx - .44, gy - .03, gz + .24), .16, PELO_G, 32, (1, .9, .55))
    hoc = esfera((gx - .60, gy - .12, gz + .1), .09, PELO, 24, (1.2, .9, .75))
    esfera((gx - .69, gy - .17, gz + .13), .028, NARIZ, 12)
    for s in (-1, 1):
        o = cilindro((gx - .40 + s * .09, gy + .0, gz + .37), .07, .14, PELO_G, 12, rot=(rad(-15), rad(s * 22), 0), r2=.005)
    for s in (-.1, .12):
        esfera((gx - .44 + s, gy - .28, gz + .05), .07, PELO, 16, (1.9, .7, .6))
    cola = esfera((gx + .45, gy - .15, gz + .16), .14, PELO, 24, (.8, 1.2, .55))
    for k in range(2):                                               # ojos cerrados: arquitos
        cilindro((gx - .53, gy - .19 + k * .12, gz + .24), .012, .06, NARIZ, 8, rot=(0, rad(90), rad(20)))

    # ---------- camino de placas hacia el deck
    for k in range(9):
        y = fy - 1.75 - k * .62; x = CX + .9 + math.sin(k * .5) * .35
        caja('placa', (x, y, .03), (1.0, .48, .06), PLACA, .02, rot=(0, 0, rad(R.uniform(-4, 4))))

    # ---------- bambú a la izquierda del camino y pinos
    def bambu(x, y):
        for k in range(7):
            bx, by = x + R.uniform(-.25, .25), y + R.uniform(-.25, .25); h = R.uniform(2.4, 3.6)
            inc = (R.uniform(-.12, .12), R.uniform(-.12, .12))
            cilindro((bx, by, h / 2), .035, h, BAMBU, 10, rot=(inc[0], inc[1], 0))
            for j in range(10):
                zz = h * R.uniform(.45, 1.0); a = R.uniform(0, 2 * math.pi)
                px, py = bx + math.sin(inc[1]) * zz + math.cos(a) * .18, by - math.sin(inc[0]) * zz + math.sin(a) * .18
                esfera((px, py, zz), .16, BAMBU_H, 8, (1.6, .35, .08)).rotation_euler = (R.uniform(-.6, .6), R.uniform(-.4, .4), a)
    bambu(fx0 - .8, fy + .4); bambu(fx0 - 1.6, fy - .8); bambu(fx1 + 1.0, fy + 1.3)
    def pino(x, y, h):
        cilindro((x, y, h * .08), .06 * h / 2, h * .16, TECHO, 8)
        for k in range(5):
            rr = h * (.30 - k * .05); z = h * (.15 + k * .16)
            o = cilindro((x, y, z + h * .12), rr, h * .3, PINO, 20, r2=.01)
            d = o.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('tp', 'CLOUDS'); t.noise_scale = .15; d.texture = t; d.strength = .06
    for (x, y, h) in [(-5.6, 2.6, 4.2), (-4.6, 3.8, 3.6), (4.0, 2.8, 4.4), (5.3, 1.6, 3.4), (3.0, 3.9, 3.0), (-2.6, 3.9, 2.8), (5.6, -1.2, 3.0), (-6.0, .2, 3.2)]:
        pino(x, y, h)

    # ---------- flores silleteras al frente
    def hortensia(x, y, z, r, cols):
        for i in range(150):
            a = R.uniform(0, 2 * math.pi); e = math.asin(R.uniform(.05, 1)); d = r * R.uniform(.8, 1)
            esfera((x + d * math.cos(a) * math.cos(e), y + d * math.sin(a) * math.cos(e), z + d * math.sin(e) * .8), r * .15, FLOR[R.choice(cols)], 8, (1, 1, .7))
        esfera((x, y, z - r * .35), r * .95, HOJA, 16, (1.25, 1.25, .45))
    def girasol(x, y, z, r):
        cilindro((x, y, z / 2), .02, z, HOJA, 8)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r * .4, depth=.04, location=(x, y - .02, z), rotation=(rad(70), 0, 0))
        c = bpy.context.object; c.data.materials.append(mat('centro', (.25, .12, .04), rough=.9))
        for k in range(14):
            a = k / 14 * 2 * math.pi
            p = esfera((x + math.cos(a) * r * .7, y - .03 + math.sin(a) * r * .2, z + math.sin(a) * r * .65), r * .22, FLOR[4], 10, (1.6, .5, .3))
            p.rotation_euler = (rad(70), 0, a)
    for i in range(60):
        a = R.uniform(rad(195), rad(345)); rr = R.uniform(4.6, 6.8)
        x, y = rr * math.cos(a), rr * math.sin(a)
        if abs(x - (CX + .9)) < .8: continue                          # deja libre el camino
        t = R.random()
        if t < .55: hortensia(x, y, .35, R.uniform(.32, .45), R.choice([[0, 1, 6], [2, 3, 6]]))
        elif t < .8: girasol(x, y, R.uniform(.7, 1.0), .2)
        else:
            for k in range(5): esfera((x + R.uniform(-.25, .25), y + R.uniform(-.25, .25), R.uniform(.3, .5)), .09, FLOR[R.choice([5, 1])], 12)
            esfera((x, y, .15), .3, HOJA, 12, (1.2, 1.2, .6))

    # ---------- luz y cielo
    w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']; out = nt.nodes['World Output']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ')
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (1.0, .42, .16, 1)
    cr.color_ramp.elements[1].position = 1.0; cr.color_ramp.elements[1].color = (.80, .78, .92, 1)
    for pos, col in [(.5, (1.0, .58, .28)), (.72, (1.0, .74, .46)), (.88, (.98, .84, .66))]:
        e = cr.color_ramp.elements.new(pos); e.color = (*col, 1)
    nt.links.new(tc.outputs['Window'], sx.inputs[0]); nt.links.new(sx.outputs['Y'], cr.inputs['Fac'])
    bgc = nt.nodes.new('ShaderNodeBackground'); nt.links.new(cr.outputs['Color'], bgc.inputs['Color']); bgc.inputs['Strength'].default_value = 1.25
    bg.inputs['Color'].default_value = (.72, .80, 1.0, 1); bg.inputs['Strength'].default_value = .45
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(bgc.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    bpy.ops.object.light_add(type='SUN', rotation=(rad(76), 0, rad(-32)))
    sol = bpy.context.object; sol.data.energy = 6.5; sol.data.color = (1, .66, .38); sol.data.angle = rad(3)
    bpy.ops.object.light_add(type='POINT', location=(CX - .6, fy + .9, 1.3))
    li = bpy.context.object; li.data.energy = 160; li.data.color = (1, .62, .32); li.data.shadow_soft_size = .4; li.visible_camera = False; li.visible_glossy = False

    # ---------- cámara
    bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
    cam.data.lens = 55; cam.data.sensor_width = 36
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2
    foco = bpy.data.objects.new('foco', None); sc.collection.objects.link(foco); foco.location = (fx0 + 1.9, fy - .4, .9)
    cam.data.dof.focus_object = foco
    tr = cam.constraints.new('TRACK_TO'); tr.target = foco; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    return sc, cam, foco

# ------------------------------------------------------------------ toma: acercamiento lento con giro suave
def camara(cam, foco, u):
    """u: 0..1 a lo largo de la toma."""
    e = u * u * (3 - 2 * u)
    ang = rad(-62 + 16 * e)                       # gira de izquierda a frente
    dist = 21.0 - 7.5 * e
    alt = 8.2 - 4.0 * e
    cx, cy = -.2, -.4
    cam.location = (cx + dist * math.cos(ang) * .55, cy + dist * math.sin(ang), alt)
    foco.location = (-.6 + .3 * e, -.6 + .1 * e, .9 - .2 * e)
    cam.data.dof.aperture_fstop = 1.6 - .5 * e

U0 = float(os.environ.get('U0', '0'))
def render(salida, w=1080, h=1920, muestras=48, ini=1, fin=150, paso=1, total=150):
    sc, cam, foco = construir()
    if os.environ.get('MOTOR') == 'EEVEE':
        sc.render.engine = 'BLENDER_EEVEE'
        ee = sc.eevee; ee.taa_render_samples = int(os.environ.get('TAA', '32'))
        for k, v in dict(use_raytracing=True, use_shadows=True, shadow_ray_count=2, shadow_step_count=8, use_gtao=True,
                         fast_gi_method='GLOBAL_ILLUMINATION', use_volumetric_shadows=True).items():
            if hasattr(ee, k): setattr(ee, k, v)
        if hasattr(ee, 'ray_tracing_options'):
            ee.ray_tracing_options.resolution_scale = '2'
    else:
        sc.render.engine = 'CYCLES'
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = muestras; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
    cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.max_bounces = 4; cy.volume_bounces = 1; cy.volume_step_rate = 4; cy.caustics_reflective = False; cy.caustics_refractive = False
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.1
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    for f in range(ini, fin + 1, paso):
        camara(cam, foco, U0 + (1 - U0) * (f - 1) / max(1, total - 1))
        sc.render.filepath = salida.replace('####', '%04d' % f)
        if os.path.exists(sc.render.filepath): continue
        bpy.ops.render.render(write_still=True)
        print('cuadro', f, flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    salida = a[0]; w, h, m = (int(x) for x in (a[1:4] if len(a) >= 4 else (1080, 1920, 48)))
    ini, fin, paso = (int(x) for x in (a[4:7] if len(a) >= 7 else (1, 150, 1)))
    total = int(a[7]) if len(a) >= 8 else 150
    render(salida, w, h, m, ini, fin, paso, total)
