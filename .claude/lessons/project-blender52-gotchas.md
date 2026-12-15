---
name: project-blender52-gotchas
description: "Blender 5.2 + MCP addon pitfalls found on the Basement reel (render colour mgmt, PH texture import, decimating trees, viewport artifacts)"
metadata:
  node_type: memory
  type: project
  originSessionId: c3ce2ab3-dc96-4580-a083-12686f23ef8e
  modified: 2026-12-01T12:19:21.304Z
---

Found 2026-11-30 while building `basement\basement.blend` (Blender 5.2.4, MCP addon protocol 16):

- **PNG output ignored AgX look**: `render.image_settings.color_management` was `OVERRIDE` (AgX, no look) so saved renders skipped "AgX - Medium High Contrast" and `view_settings.exposure` did nothing. Always set `FOLLOW_SCENE` before rendering stills/sequences. Also `image_settings.media_type = "IMAGE"` before `file_format = "PNG"`.
- **PH texture import with apply_to** creates one material copy per object (`<tex>_material_<obj>`), UV-mapped. Custom bmesh boxes have no UVs → smeared normal map (diagonal streaks). Rewire ONE shared material to Object coords + Box projection and reassign.
- **Soil objects sharing a strata material** need the Texture Coordinate node's `object` set to the main earth block, otherwise seams show between earth and backfill pieces. Don't bevel boolean-cut earth blocks (groove lines at joins).
- **Decimate Collapse on PH trees**: leaf cards collapse into nothing and wood plateaus (many islands). Thin whole leaf-card islands + scale cards up instead; when merging meshes via bmesh, add material slots BEFORE `bm.to_mesh` or all indices reset to 0.
- **Viewport dashed lines** came from `display_type="BOUNDS"` volume boxes and wire cutters — hide with `hide_set(True)`; they don't render.
- Sketchfab search works even when status says "off"; thumbnails can be wrong (a "cat" was a chibi human) — always `look` after import. Poly Pizza needs the addon update.
- 5.x compositor: `scene.compositing_node_group` = CompositorNodeTree group with NodeGroupOutput; node settings are input sockets (Glare "Type" = "Fog Glow"); use ShaderNodeMix for mixes.

- GN in 5.2: Distribute Points on Faces (RANDOM) has no "Density Factor" — feed a field into "Density". Random Value sockets are dynamic (find by name+type). `CollectionObject` has only `.light_linking` (no `.object`); light-link exclusion = collection of objects all set `link_state="EXCLUDE"`.
- Render cost on the Quadro M1200 (EEVEE 24 spp + motion blur): instanced PH grass scales with instance vertex count (1.5k instances of large clumps = +23 s/frame; low-poly mid/small/tall at ~1k instances = +5 s). Realize Instances is SLOWER. Shadows were not the cost. Benchmark any scatter before a long render.
- Bigger wins found later (Basement Visual Leap): the 2 PH jacaranda trees' SHADOWS cost ~5.7 s/frame even when off-screen, invisible under storm light -> key `visible_shadow` off outside sunny shots. `eevee.light_threshold` 0.01 -> 0.03 saved ~5 s/frame (mean diff 1/255). `shadow_step_count` 3 was SLOWER. Profile by toggling groups/settings on one full-res frame in one process.
- PH HDRI "puresky" suns peak ~70 000: clamp the env colour (VectorMath MINIMUM) and set `world.sun_threshold` huge when a sun lamp is the key, else EEVEE extracts a second sun.

- (Cave reel, 2026-12-01) EEVEE SKIPS objects with `display_type` BOUNDS/WIRE in final renders: volume boxes set to BOUNDS never rendered. Keep TEXTURED, hide with `hide_set(True)` only.
- A big planar cut face built as one n-gon + smooth shading = long diagonal shading streaks (bent boundary normals across fan triangles). Set `use_smooth=False` on faces with |normal.y|>0.995.
- Coplanar floors must stay EXACTLY coplanar: a 4 mm offset made every live EXACT boolean collapse the rock to <100 verts. EXACT gives new intersection verts no interior data: blur-heal them in GN.
- Stacked live booleans: EXACT collapsed the mesh (trench+intake+flue); MANIFOLD handled the full stack. Avoid cutters nearly tangent to the cut plane (1 cm slivers).
- Poly Haven fir_tree_01 / pine_tree_01 gltf .bin = 0.48 / 0.95 GB (scan-dense) - unusable here. fir_sapling_medium decimated to 30% (~127k faces) x12 instances fits the 4 GB GPU; ~35 full-res instances crashed renders. Center split assets from vertex coords, not stale bound_box.
- Appended asset collections must NOT be linked into the scene (use_fake_user only) or the source renders at the origin.
- The Bash tool gets killed when the tool host reconnects: run long Blender jobs with run_in_background.
- (Cave Gate 4) GN modifier inputs in 5.2: `md["Socket_1"]` is GONE -> value/keyframe path is `modifiers["<name>"].properties.inputs.Socket_1.value`.
- Several NESTED live EXACT booleans enabled at once (partial cutters inside full ones) = access-violation crash. Keep stage cutters' modifiers OFF and enable one set per bake.
- Fitting a camera on an ANIMATED rig: any depsgraph update snaps rig/camera back to their keys, so candidates are silently ignored. `animation_data_clear()` on rig, camera and camera data first (in memory, never saved).
- One keyable global for many materials/world: scene custom prop (`sc["frost"]`, keyframe '["frost"]') read by an Attribute node with `attribute_type="VIEW_LAYER"`.
- A sine-shear "vein" pattern evaluated on a horizontal floor prints parallel zebra stripes - mask such patterns to walls (normal.z).
- `obj.ray_cast` needs evaluated mesh: fails on objects hidden at the current frame -> use `mathutils.bvhtree.BVHTree.FromPolygons` on the mesh data.

- (Veins v2, 2026-12-09) AgX (any look) cannot render a saturated cyan sky: R channel never drops below ~102/255. Khronos PBR Neutral reproduces target sRGB within ~5/255; calibrate colours by rendering 16x16 swatches and solving.
- Building a world matrix from `Vector.to_4d()` columns gives w=1 -> projective, skewed matrix (scale 2.0/0.93/1.48). Fill a `Matrix.Identity(4)` column by column instead.
- Bone-parenting an object without moving it: `matrix_parent_inverse = (rig.matrix_world @ pbone.matrix @ Translation((0, bone.length, 0))).inverted()`, then `matrix_basis = old_world`.
- Raycasting skin for placement after a boolean window: disable the boolean (show_viewport) first, or rays fall into the hole.

**How to apply:** check these before any Blender 5.x build/render on this PC. Related: [[project-render-stability]], [[project-dam-pipeline]]
