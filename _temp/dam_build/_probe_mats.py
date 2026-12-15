import bpy
from collections import Counter
for c in bpy.data.collections:
    if not any(k in c.name for k in ("fir_sapling__a","fir_sapling_medium__a","pine_sapling_small__a","tree_small_02","island_tree_02","searsia_lucida__a","grass_medium_02__c","fern_02__b","rock_moss_set_01__rock01","namaqualand_boulder_04","street_lamp","boulder_01","shrub_02__a","pine_roots__a","namaqualand_cliff","mountainside")): continue
    for o in c.objects:
        cnt = Counter(p.material_index for p in o.data.polygons)
        print(c.name, o.name, [(o.data.materials[i].name if o.data.materials[i] else None, n) for i, n in sorted(cnt.items())], "uv", len(o.data.uv_layers))
