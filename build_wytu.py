import bpy
import bmesh
import math
import os

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# ============================================================
# PARAMETERS (from floor plan analysis)
# ============================================================
BLD_W = 60.0      # building width (X)
BLD_D = 33.0      # building depth (Y)
FLOOR_H = 3.5     # floor-to-floor height
SLAB_T = 0.25     # slab thickness
WALL_T = 0.25     # wall thickness
COL_W = 0.5       # column width
COL_D = 0.5       # column depth
PARAPET_H = 1.2   # parapet height

# Column grid from floor plan analysis
COL_X = [0.87, 14.2, 18.1, 22.1, 34.8, 41.0, 42.5, 43.7, 44.6, 46.3, 47.5, 60.87]
COL_Y = [0.87, 9.0, 16.1, 19.0, 28.1, 31.5, 33.8]

# Window parameters
WIN_W = 1.2
WIN_H = 2.2
WIN_SILL = 1.0
WIN_X = [3.0, 5.0, 7.0, 9.0, 11.0, 13.0, 16.5, 18.5, 20.5, 22.5, 24.5, 26.5, 29.0, 31.0, 33.0, 35.0, 37.0, 39.0, 41.5, 43.5, 45.5, 47.5, 49.5, 51.5, 53.5, 55.5, 57.5]
WIN_Y = [3.0, 5.5, 8.0, 10.5, 13.0, 15.5, 18.5, 21.0, 23.5, 26.0, 28.5]

# ============================================================
# MATERIALS
# ============================================================
def create_material(name, color, roughness=0.5, metallic=0.0, transmission=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if transmission > 0:
            bsdf.inputs["Transmission Weight"].default_value = transmission
            bsdf.inputs["Alpha"].default_value = alpha
            mat.blend_method = 'BLENDED'
            mat.shadow_method = 'HASHED'
    return mat

mat_concrete = create_material("Concrete", (0.7, 0.7, 0.72), roughness=0.8, metallic=0.0)
mat_white = create_material("WhitePaint", (0.92, 0.93, 0.95), roughness=0.7, metallic=0.0)
mat_glass = create_material("Glass", (0.2, 0.3, 0.45), roughness=0.05, metallic=0.0, transmission=0.85, alpha=0.3)
mat_roof = create_material("RoofConcrete", (0.55, 0.55, 0.58), roughness=0.85, metallic=0.0)
mat_tank = create_material("WaterTank", (0.3, 0.5, 0.7), roughness=0.6, metallic=0.3)
mat_canopy = create_material("CanopyMetal", (0.4, 0.42, 0.45), roughness=0.4, metallic=0.8)
mat_accent = create_material("AccentBlue", (0.15, 0.35, 0.65), roughness=0.3, metallic=0.1)

# ============================================================
# HELPER FUNCTIONS
# ============================================================
def create_box(name, size, location, rotation=(0,0,0), material=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    if material:
        if obj.data.materials:
            obj.data.materials[0] = material
        else:
            obj.data.materials.append(material)
    return obj

def create_cylinder(name, radius, depth, location, rotation=(0,0,0), material=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    if material:
        if obj.data.materials:
            obj.data.materials[0] = material
        else:
            obj.data.materials.append(material)
    return obj

def boolean_cut(target, cutter):
    """Cut target with cutter object"""
    mod = target.modifiers.new(name="BooleanCut", type='BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

def create_wall_with_windows(name, width, depth, height, location, window_positions, axis='X', material=mat_white, glass_mat=mat_glass):
    """Create a wall with window openings"""
    # Create wall
    wall = create_box(name, (width, depth, height), location, material=material)
    
    # Create window cutters and glass panes
    for i, pos in enumerate(window_positions):
        if axis == 'X':  # Front/rear wall - windows along X
            cutter_loc = (pos, location[1] - 0.05, WIN_SILL + WIN_H/2)
            glass_loc = (pos, location[1], WIN_SILL + WIN_H/2)
        else:  # Side walls - windows along Y
            cutter_loc = (location[0] - 0.05, pos, WIN_SILL + WIN_H/2)
            glass_loc = (location[0], pos, WIN_SILL + WIN_H/2)
        
        # Cutter (slightly larger than window)
        cutter = create_box(f"{name}_cutter_{i}", (WIN_W, depth + 0.1, WIN_H), cutter_loc)
        boolean_cut(wall, cutter)
        
        # Glass pane
        if axis == 'X':
            glass = create_box(f"{name}_glass_{i}", (WIN_W - 0.02, 0.02, WIN_H), glass_loc, material=glass_mat)
        else:
            glass = create_box(f"{name}_glass_{i}", (0.02, WIN_W - 0.02, WIN_H), glass_loc, material=glass_mat)
    
    return wall

# ============================================================
# BUILD MODEL
# ============================================================

# Create collections for organization
collections = {}
for name in ["Structure", "Envelope", "Interior", "Roof", "Circulation", "Site"]:
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    collections[name] = coll

def link_to_collection(obj, coll_name):
    # Unlink from current collections
    for coll in obj.users_collection:
        coll.objects.unlink(obj)
    collections[coll_name].objects.link(obj)

# --- COLUMNS ---
col_obj = create_box("Column_Proto", (COL_W, COL_D, FLOOR_H), (0,0,0), material=mat_concrete)
for floor in range(3):
    z_base = floor * FLOOR_H
    for x in COL_X:
        for y in COL_Y:
            col = col_obj.copy()
            col.data = col_obj.data.copy()
            col.location = (x, y, z_base)
            link_to_collection(col, "Structure")
bpy.data.objects.remove(col_obj, do_unlink=True)

# --- FLOOR SLABS ---
for floor in range(4):  # Ground, 1st, 2nd, Roof
    z = floor * FLOOR_H
    slab = create_box(f"Slab_L{floor}", (BLD_W, BLD_D, SLAB_T), (BLD_W/2, BLD_D/2, z + SLAB_T/2), material=mat_concrete if floor < 3 else mat_roof)
    link_to_collection(slab, "Structure")

# --- EXTERNAL WALLS ---
# Ground floor walls (3.25m high above slab)
wall_h = FLOOR_H - SLAB_T

# Front wall (Y=0)
front_wall = create_wall_with_windows("FrontWall_GF", BLD_W, WALL_T, wall_h, 
    (BLD_W/2, WALL_T/2, SLAB_T + wall_h/2), WIN_X, axis='X', material=mat_white)
link_to_collection(front_wall, "Envelope")

# Rear wall (Y=BLD_D)
rear_wall = create_wall_with_windows("RearWall_GF", BLD_W, WALL_T, wall_h,
    (BLD_W/2, BLD_D - WALL_T/2, SLAB_T + wall_h/2), WIN_X, axis='X', material=mat_white)
link_to_collection(rear_wall, "Envelope")

# Left wall (X=0)
left_wall = create_wall_with_windows("LeftWall_GF", WALL_T, BLD_D, wall_h,
    (WALL_T/2, BLD_D/2, SLAB_T + wall_h/2), WIN_Y, axis='Y', material=mat_white)
link_to_collection(left_wall, "Envelope")

# Right wall (X=BLD_W)
right_wall = create_wall_with_windows("RightWall_GF", WALL_T, BLD_D, wall_h,
    (BLD_W - WALL_T/2, BLD_D/2, SLAB_T + wall_h/2), WIN_Y, axis='Y', material=mat_white)
link_to_collection(right_wall, "Envelope")

# First floor walls
for wall_name, loc in [("FrontWall_F1", (BLD_W/2, WALL_T/2, FLOOR_H + SLAB_T + wall_h/2)),
                       ("RearWall_F1", (BLD_W/2, BLD_D - WALL_T/2, FLOOR_H + SLAB_T + wall_h/2)),
                       ("LeftWall_F1", (WALL_T/2, BLD_D/2, FLOOR_H + SLAB_T + wall_h/2)),
                       ("RightWall_F1", (BLD_W - WALL_T/2, BLD_D/2, FLOOR_H + SLAB_T + wall_h/2))]:
    axis = 'X' if 'Front' in wall_name or 'Rear' in wall_name else 'Y'
    w = create_wall_with_windows(wall_name, BLD_W if axis=='X' else WALL_T, 
                                 WALL_T if axis=='X' else BLD_D, wall_h, loc,
                                 WIN_X if axis=='X' else WIN_Y, axis=axis, material=mat_white)
    link_to_collection(w, "Envelope")

# Second floor walls
for wall_name, loc in [("FrontWall_F2", (BLD_W/2, WALL_T/2, 2*FLOOR_H + SLAB_T + wall_h/2)),
                       ("RearWall_F2", (BLD_W/2, BLD_D - WALL_T/2, 2*FLOOR_H + SLAB_T + wall_h/2)),
                       ("LeftWall_F2", (WALL_T/2, BLD_D/2, 2*FLOOR_H + SLAB_T + wall_h/2)),
                       ("RightWall_F2", (BLD_W - WALL_T/2, BLD_D/2, 2*FLOOR_H + SLAB_T + wall_h/2))]:
    axis = 'X' if 'Front' in wall_name or 'Rear' in wall_name else 'Y'
    w = create_wall_with_windows(wall_name, BLD_W if axis=='X' else WALL_T,
                                 WALL_T if axis=='X' else BLD_D, wall_h, loc,
                                 WIN_X if axis=='X' else WIN_Y, axis=axis, material=mat_white)
    link_to_collection(w, "Envelope")

# --- ROOF PARAPETS ---
roof_z = 3 * FLOOR_H
parapet_locations = [
    ("Parapet_Front", (BLD_W/2, WALL_T/2, roof_z + SLAB_T + PARAPET_H/2), (BLD_W, WALL_T, PARAPET_H)),
    ("Parapet_Rear", (BLD_W/2, BLD_D - WALL_T/2, roof_z + SLAB_T + PARAPET_H/2), (BLD_W, WALL_T, PARAPET_H)),
    ("Parapet_Left", (WALL_T/2, BLD_D/2, roof_z + SLAB_T + PARAPET_H/2), (WALL_T, BLD_D, PARAPET_H)),
    ("Parapet_Right", (BLD_W - WALL_T/2, BLD_D/2, roof_z + SLAB_T + PARAPET_H/2), (WALL_T, BLD_D, PARAPET_H)),
]
for name, loc, size in parapet_locations:
    p = create_box(name, size, loc, material=mat_white)
    link_to_collection(p, "Roof")

# --- WATER TANKS ON ROOF ---
for x in [10.0, 30.0, 50.0]:
    for y in [8.0, 25.0]:
        tank = create_cylinder(f"WaterTank_{x}_{y}", 1.5, 2.0, 
            (x, y, roof_z + SLAB_T + 0.1 + 1.0), material=mat_tank)
        link_to_collection(tank, "Roof")

# --- ENTRANCE CANOPY ---
canopy = create_box("Canopy", (8.0, 3.5, 0.3), (26.0 + 4.0, -3.5 + 1.75, 3.0 + 0.15), material=mat_canopy)
link_to_collection(canopy, "Envelope")
canopy_col1 = create_box("CanopyCol1", (0.3, 0.3, 3.0), (26.0, -3.5, 1.5), material=mat_canopy)
link_to_collection(canopy_col1, "Envelope")
canopy_col2 = create_box("CanopyCol2", (0.3, 0.3, 3.0), (33.7, -3.5, 1.5), material=mat_canopy)
link_to_collection(canopy_col2, "Envelope")

# --- STAIRCASES ---
stair_w, stair_d = 2.5, 4.0
for stair_name, x, y in [("Stair1", 12.0, 10.0), ("Stair2", 45.5, 10.0)]:
    for floor in range(4):
        z = floor * FLOOR_H + SLAB_T
        stair = create_box(f"{stair_name}_F{floor}", (stair_w, stair_d, SLAB_T), 
            (x + stair_w/2, y + stair_d/2, z + SLAB_T/2), material=mat_concrete)
        link_to_collection(stair, "Circulation")
    
    # Stair enclosure walls
    sw1 = create_box(f"{stair_name}_Wall1", (stair_w, WALL_T, 3*FLOOR_H + PARAPET_H), 
        (x + stair_w/2, y + stair_d + WALL_T/2, (3*FLOOR_H + PARAPET_H)/2), material=mat_white)
    link_to_collection(sw1, "Circulation")
    sw2 = create_box(f"{stair_name}_Wall2", (WALL_T, stair_d, 3*FLOOR_H + PARAPET_H),
        (x + WALL_T/2, y + stair_d/2, (3*FLOOR_H + PARAPET_H)/2), material=mat_white)
    link_to_collection(sw2, "Circulation")

# --- INTERIOR CORRIDOR WALLS ---
corridor_h = FLOOR_H - SLAB_T
for floor in range(3):
    z_base = floor * FLOOR_H + SLAB_T
    # Longitudinal corridors
    cw1 = create_box(f"CorrWall1_F{floor}", (BLD_W - 4.0, 0.15, corridor_h),
        (BLD_W/2, 10.0, z_base + corridor_h/2), material=mat_white)
    link_to_collection(cw1, "Interior")
    cw2 = create_box(f"CorrWall2_F{floor}", (BLD_W - 4.0, 0.15, corridor_h),
        (BLD_W/2, 23.0, z_base + corridor_h/2), material=mat_white)
    link_to_collection(cw2, "Interior")
    # Cross corridors
    cc1 = create_box(f"CrossCorr1_F{floor}", (0.15, 13.0, corridor_h),
        (15.0, 16.5, z_base + corridor_h/2), material=mat_white)
    link_to_collection(cc1, "Interior")
    cc2 = create_box(f"CrossCorr2_F{floor}", (0.15, 13.0, corridor_h),
        (45.0, 16.5, z_base + corridor_h/2), material=mat_white)
    link_to_collection(cc2, "Interior")

# --- SIGNAGE ---
sign_base = create_box("Sign_Base", (12.0, 0.1, 1.5), (24.0 + 6.0, -0.2, 2.0 + 0.75), material=mat_accent)
link_to_collection(sign_base, "Envelope")
sign_text = create_box("Sign_Text", (11.5, 0.15, 1.2), (24.25 + 5.75, -0.25, 2.15 + 0.6), material=mat_white)
link_to_collection(sign_text, "Envelope")

# ============================================================
# LIGHTING AND CAMERA
# ============================================================
# Sun light
bpy.ops.object.light_add(type='SUN', location=(0, 0, 50))
sun = bpy.context.active_object
sun.data.energy = 5.0
sun.rotation_euler = (math.radians(45), math.radians(30), 0)

# Fill light
bpy.ops.object.light_add(type='AREA', location=(30, -20, 20))
fill = bpy.context.active_object
fill.data.energy = 100
fill.data.size = 10

# Camera for front view
bpy.ops.object.camera_add(location=(30, -40, 15))
cam_front = bpy.context.active_object
cam_front.name = "Camera_Front"
cam_front.rotation_euler = (math.radians(75), 0, math.radians(90))
bpy.context.scene.camera = cam_front

# Camera for iso view
bpy.ops.object.camera_add(location=(60, -60, 40))
cam_iso = bpy.context.active_object
cam_iso.name = "Camera_Iso"
cam_iso.rotation_euler = (math.radians(60), 0, math.radians(135))

# Camera for side view
bpy.ops.object.camera_add(location=(-40, 16.5, 15))
cam_side = bpy.context.active_object
cam_side.name = "Camera_Side"
cam_side.rotation_euler = (math.radians(75), 0, 0)

# Camera for top view
bpy.ops.object.camera_add(location=(30, 16.5, 60))
cam_top = bpy.context.active_object
cam_top.name = "Camera_Top"
cam_top.rotation_euler = (0, 0, 0)

# Camera for rear 3/4
bpy.ops.object.camera_add(location=(30, 70, 15))
cam_rear = bpy.context.active_object
cam_rear.name = "Camera_Rear"
cam_rear.rotation_euler = (math.radians(75), 0, math.radians(-90))

# Camera for front 3/4
bpy.ops.object.camera_add(location=(60, -40, 15))
cam_f34 = bpy.context.active_object
cam_f34.name = "Camera_Front34"
cam_f34.rotation_euler = (math.radians(75), 0, math.radians(60))

# ============================================================
# RENDER SETTINGS
# ============================================================
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 128
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.film_transparent = True
scene.view_settings.view_transform = 'AgX'

# ============================================================
# EXPORT GLB
# ============================================================
output_dir = os.path.dirname(bpy.data.filepath) or "C:/Users/NYAN SWAN SAUNG/wytu_blender"
glb_path = os.path.join(output_dir, "WYTU_Main_Building.glb")
bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=False)

print(f"Exported GLB to {glb_path}")

# ============================================================
# RENDER VIEWS
# ============================================================
views = [
    ("Camera_Front", "WYTU_Front.png"),
    ("Camera_Front34", "WYTU_Front34.png"),
    ("Camera_Rear", "WYTU_Rear34.png"),
    ("Camera_Side", "WYTU_Side.png"),
    ("Camera_Iso", "WYTU_Aerial.png"),
    ("Camera_Top", "WYTU_Top.png"),
]

for cam_name, fname in views:
    cam = bpy.data.objects[cam_name]
    scene.camera = cam
    scene.render.filepath = os.path.join(output_dir, fname)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {fname}")

# Save blend file
blend_path = os.path.join(output_dir, "WYTU_Main_Building.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(f"Saved blend file to {blend_path}")

