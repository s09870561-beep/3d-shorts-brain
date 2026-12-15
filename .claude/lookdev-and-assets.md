@'
# Senior LookDev, Texture, Color, Lighting & Asset Sourcing Rules

Apply these standards to every shader, light, and imported asset so renders look like an experienced 3D artist crafted them—never flat, plastic, or AI-generated.

## 1. Asset Sourcing Rule (No Primitive "Slop" Modeling)
- Build ONLY structural/geometric elements procedurally in Python (terrain cutaways, tunnels, pipes, planks, crates, bamboo beams, simple stairs, water volumes).
- NEVER write Python bmesh code to approximate organic subjects (humans, frogs, trees, cloth folds, backpacks, intricate vintage props).
- If a required organic/hero asset is missing from Poly Haven, Sketchfab, or BlenderKit, place a labeled ANCHOR_* Empty in 08_Asset_Anchors and ask the user to supply a .glb/.fbx from Image-to-3D (Meshy, Tripo, Hunyuan3D, or Rodin).

## 2. Cleaning Up AI-Generated & Downloaded Models (.glb / .fbx)
Whenever an external or AI-generated mesh is imported, ALWAYS run this lookdev cleanup pass:
- Apply true metric scale (e.g., human ~1.7m, oil lamp ~0.3m) and apply transforms so shaders and physics behave accurately.
- Fix plastic/wet AI textures: inspect Principled BSDF Roughness—if cloth, dirt, wood, or skin has uniform glossy roughness (< 0.45), route Roughness through a Map Range (0.55-0.92) or blend in a procedural Noise breakup.
- Kill unintended bright Emission or flat baked shadows on Base Color; add subtle Bump (Strength 0.15-0.30) from the Base Color luminance if no Normal map is present.
- Enable Smooth / Auto Smooth shading and verify face normals are not inverted.

## 3. Color Palette & Albedo Discipline (No Clipped CG Colors)
- NEVER use pure white (1.0, 1.0, 1.0) or pure black (0.0, 0.0, 0.0) in Base Color. Keep realistic PBR albedo values strictly between 0.03 (darkest charcoal/mud) and 0.80 (brightest white) so lighting and shadows never clip.
- 60-30-10 Rule: 60% muted environment/soil base (Saturation 0.45-0.65), 30% secondary structure/foliage, 10% high-contrast focal accents (lantern fire, glowing airflow, red dirt warning, hero prop).
- Keep backgrounds slightly cooler and lower contrast than the hero subject so the viewer's eye locks onto the story beat immediately on a phone screen.

## 4. Textures, Roughness Breakup & Surface Imperfection
- Ban single-value plastic Roughness: every hero shader MUST vary Roughness across the surface using either a PBR Roughness map or a procedural Noise -> Map Range node (e.g., dry dusty clay ceiling 0.92 vs damp lower tunnel walls 0.35-0.55).
- Cavity Dirt & Edge Realism: multiply a ShaderNodeAmbientOcclusion (Distance 0.3-0.6m) slightly into Base Color (Factor 0.25-0.45) so corners, crevices, and room floors naturally darken and look grounded.
- Bevel Every Hard Edge: never leave razor-sharp 90-degree CG corners on wood, stone, metal, or architecture. Apply a subtle Bevel modifier (0.008-0.02m, 2 segments) or ShaderNodeBevel so rims catch realistic light highlights.
- Subtle Layered Bump: keep bump strength realistic (0.15-0.38) and combine large macro surface undulation with fine micro grain—never crank bump to 1.0.

## 5. Senior Lighting & Atmosphere Rules
- Motivated Light Only: every major light must belong to a visible source (sun, moon, oil lamp, stove fire, flashlight, blast). Never place random flat floodlights that erase shadow depth.
- Warm-vs-Cool Separation: pair warm practical keys (2200K-3000K amber/orange) against cool ambient/fill shadows (6500K-9000K teal/indigo).
- Silhouette Rim Lighting: add low-energy cool rim/back lights behind key characters and dark props so they separate cleanly from dark walls (passes the "squint test").
- Realistic Shadow Softness: never set Point or Area light radius to 0. Match physical source size (0.08-0.25m for flames/lamps, 1.5-3.0m for soft sky bounce).
- Depth Separation: keep Depth of Field OFF on Telephoto Cutaway (75mm) technical reads so diagrams stay crisp, and enable subtle Depth of Field (F-Stop 4.0-5.6) on tight Character Push (50mm) shots to separate foreground from background.
'@ | Set-Content -Path ".claude\rules\lookdev-and-assets.md" -Encoding UTF8