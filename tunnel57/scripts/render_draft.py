# Background DRAFT render for motion review (NOT the final): half res, low samples, with soundtrack.
import bpy
sc = bpy.context.scene
exec(bpy.data.texts["t57_handlers.py"].as_string())   # live 145 m counter
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 12
sc.render.use_motion_blur = False
ims = sc.render.image_settings
ims.media_type = 'VIDEO'; ims.file_format = 'FFMPEG'
ff = sc.render.ffmpeg; ff.format = 'MPEG4'; ff.codec = 'H264'; ff.constant_rate_factor = 'MEDIUM'
ff.audio_codec = 'AAC'; ff.audio_bitrate = 192; ff.audio_mixrate = 48000
sc.render.use_sequencer = True
sc.render.filepath = r"D:\3d shorts\tunnel57\renders\Tunnel57_DRAFT_"
bpy.ops.render.render(animation=True)
