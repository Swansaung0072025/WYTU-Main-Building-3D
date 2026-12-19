import bpy

# Check Blender version and material API
print("Blender version:", bpy.app.version)

# Test material creation
mat = bpy.data.materials.new(name="TestGlass")
mat.use_nodes = True
nodes = mat.node_tree.nodes
bsdf = nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.2, 0.3, 0.45, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Transmission Weight"].default_value = 0.85
    bsdf.inputs["Alpha"].default_value = 0.3

print("Material settings:", dir(mat))
print("blend_method" in dir(mat))
if "blend_method" in dir(mat):
    print("blend_method options:", mat.blend_method)
