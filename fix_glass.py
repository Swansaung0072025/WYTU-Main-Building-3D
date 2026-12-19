# Fix the glass material - use correct socket names for Blender 5.3
import re

with open("build_wytu_bonsai.py", "r") as f:
    content = f.read()

# Replace the glass material creation with a simpler approach
old_create_material = '''def create_material(name, color, roughness=0.5, metallic=0.0, transmission=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if transmission > 0:
            bsdf.inputs["Transmission"].default_value = transmission
            bsdf.inputs["Alpha"].default_value = alpha
            mat.blend_method = 'BLEND'
            mat.shadow_method = 'HASHED'
    return mat'''

new_create_material = '''def create_material(name, color, roughness=0.5, metallic=0.0, transmission=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if transmission > 0:
            # Try different socket names for transmission
            try:
                bsdf.inputs["Transmission Weight"].default_value = transmission
            except KeyError:
                try:
                    bsdf.inputs["Transmission"].default_value = transmission
                except KeyError:
                    pass
            bsdf.inputs["Alpha"].default_value = alpha
    return mat'''

content = content.replace(old_create_material, new_create_material)

with open("build_wytu_bonsai.py", "w") as f:
    f.write(content)

print("Fixed glass material")
