import bpy
e=bpy.context.scene.eevee
print('POOL',getattr(e,'shadow_pool_size',None),'RES',getattr(e,'shadow_resolution_scale',None),'RAYS',getattr(e,'shadow_ray_count',None),getattr(e,'shadow_step_count',None))
e.shadow_resolution_scale=0.5
try: e.shadow_pool_size='1024'
except Exception as x: print('pool',x)
print('NOW',e.shadow_pool_size,e.shadow_resolution_scale)
