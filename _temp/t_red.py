import bpy
m = bpy.data.materials['MAT_WETICE']
for n in m.node_tree.nodes:
    if n.name == 'Mix':
        n.inputs[7].default_value = (0.8, 0.05, 0.05, 1)
    if n.name == 'Mix.001':
        n.inputs[7].default_value = (0.05, 0.05, 0.8, 1)
print('RED SET')
