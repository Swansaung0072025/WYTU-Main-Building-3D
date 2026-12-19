import bpy
import os
import math
import bonsai.tool as tool

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# ============================================================
# LOAD IFC PROJECT
# ============================================================
ifc_path = "C:/Users/NYAN SWAN SAUNG/wytu_project/wytu_blender/WYTU_Main_Building.ifc"
bpy.ops.bim.load_project(filepath=ifc_path)
print("IFC loaded")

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
            mat.blend_method = 'BLEND'
    return mat

mat_concrete = create_material("Concrete", (0.7, 0.7, 0.72), roughness=0.8, metallic=0.0)
mat_white = create_material("WhitePaint", (0.92, 0.93, 0.95), roughness=0.7, metallic=0.0)
mat_glass = create_material("Glass", (0.2, 0.3, 0.45), roughness=0.05, metallic=0.0, transmission=0.85, alpha=0.3)
mat_roof = create_material("RoofConcrete", (0.55, 0.55, 0.58), roughness=0.85, metallic=0.0)
mat_tank = create_material("WaterTank", (0.3, 0.5, 0.7), roughness=0.6, metallic=0.3)
mat_canopy = create_material("CanopyMetal", (0.4, 0.42, 0.45), roughness=0.4, metallic=0.8)
mat_accent = create_material("AccentBlue", (0.15, 0.35, 0.65), roughness=0.3, metallic=0.1)

ifc = tool.Ifc.get()

# Assign materials by IFC class
for obj in bpy.data.objects:
    if not hasattr(obj, "BIMObjectProperties"):
        continue
    props = obj.BIMObjectProperties
    if not props.ifc_definition_id:
        continue
    element = ifc.by_id(props.ifc_definition_id)
    if not element:
        continue
    ifc_class = element.is_a()
    
    if ifc_class in ("IfcColumn", "IfcSlab", "IfcStairFlight"):
        if obj.data.materials:
            obj.data.materials[0] = mat_concrete
        else:
            obj.data.materials.append(mat_concrete)
    elif ifc_class == "IfcWall":
        if "Parapet" in obj.name:
            if obj.data.materials:
                obj.data.materials[0] = mat_white
            else:
                obj.data.materials.append(mat_white)
        elif "Canopy" in obj.name:
            if obj.data.materials:
                obj.data.materials[0] = mat_canopy
            else:
                obj.data.materials.append(mat_canopy)
        else:
            if obj.data.materials:
                obj.data.materials[0] = mat_white
            else:
                obj.data.materials.append(mat_white)
    elif ifc_class == "IfcCovering":
        if obj.data.materials:
            obj.data.materials[0] = mat_canopy
        else:
            obj.data.materials.append(mat_canopy)
    elif ifc_class == "IfcFlowStorageDevice":
        if obj.data.materials:
            obj.data.materials[0] = mat_tank
        else:
            obj.data.materials.append(mat_tank)
    elif ifc_class == "IfcAnnotation":
        if obj.data.materials:
            obj.data.materials[0] = mat_accent
        else:
            obj.data.materials.append(mat_accent)
    elif ifc_class == "IfcOpeningElement":
        if obj.data.materials:
            obj.data.materials[0] = mat_glass
        else:
            obj.data.materials.append(mat_glass)

# ============================================================
# LIGHTING AND CAMERAS
# ============================================================
bpy.ops.object.light_add(type='SUN', location=(0, 0, 50))
sun = bpy.context.active_object
sun.data.energy = 5.0
sun.rotation_euler = (math.radians(45), math.radians(30), 0)

bpy.ops.object.light_add(type='AREA', location=(30, -20, 20))
fill = bpy.context.active_object
fill.data.energy = 100
fill.data.size = 10

cameras = [
    ("Camera_Front", (30, -40, 15), (math.radians(75), 0, math.radians(90))),
    ("Camera_Front34", (60, -40, 15), (math.radians(75), 0, math.radians(60))),
    ("Camera_Rear34", (30, 70, 15), (math.radians(75), 0, math.radians(-90))),
    ("Camera_Side", (-40, 16.5, 15), (math.radians(75), 0, 0)),
    ("Camera_Aerial", (60, -60, 40), (math.radians(60), 0, math.radians(135))),
    ("Camera_Top", (30, 16.5, 60), (0, 0, 0)),
]

for name, loc, rot in cameras:
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.name = name
    cam.rotation_euler = rot

bpy.context.scene.camera = bpy.data.objects["Camera_Front"]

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
output_dir = "C:/Users/NYAN SWAN SAUNG/wytu_project/wytu_blender"
glb_path = os.path.join(output_dir, "WYTU_Main_Building.glb")
bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=False)
print(f"Exported GLB to {glb_path}")

# ============================================================
# RENDER VIEWS
# ============================================================
views = [
    ("Camera_Front", "WYTU_Front.png"),
    ("Camera_Front34", "WYTU_Front34.png"),
    ("Camera_Rear34", "WYTU_Rear34.png"),
    ("Camera_Side", "WYTU_Side.png"),
    ("Camera_Aerial", "WYTU_Aerial.png"),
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

