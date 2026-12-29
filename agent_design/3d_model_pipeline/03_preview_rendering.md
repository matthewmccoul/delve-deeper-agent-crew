# 03 — Preview rendering: seeing the model

Python only (numpy + Pillow). No GPU, Blender, browser or Node needed. There are two viewers:

| Viewer | Shows | Use it |
|---|---|---|
| **A. Shape check** (`model_lib.render`, `rig_lib.render_view`) | shape in plain colours, no perspective | after **every** change while building |
| **B. Full look** (`reference/view_glb.py`) | textures, shine, normal maps, glow, see-through parts, perspective, flame light | on the finished file, and on any downloaded model |

# B. Full look: `view_glb.py`

```bash
python3 agent_design/3d_model_pipeline/reference/view_glb.py MODEL.glb OUT                          # even white light
python3 agent_design/3d_model_pipeline/reference/view_glb.py MODEL.glb OUT --light both             # and in a dark room, lit by its own flame
python3 agent_design/3d_model_pipeline/reference/view_glb.py MODEL.glb OUT --closeup 0,0.5,0.1,0.12 # and a close view: x,y,z,radius
```
(Run from the crew folder. `MODEL` can be `.glb`, `.gltf` or `.obj`. `OUT` is a folder you may write to.)

1. **Read what it prints first.** It lists the size, the triangles, and every material with its textures.
   "no textures (one plain colour)" means that part cannot show wood grain, soot or rust, however it is lit.
   Every `NOTE:` is something missing or ignored (a lost texture file, an unsupported feature).
2. **Open the PNGs with Read** and say what you see before judging.
   - `front`, `side`, `back`, `threequarter`, `contact_sheet` (8 angles): even white light. Judge the shape, the
     material colours, the grain and the shine here.
   - `torch_front`, `torch_threequarter`, `torch_side`, `torch_below`: a dark room, one warm flame, a plain grey wall on the
     model's -Z side. Judge here whether the parts still read when the flame is the only light.
   - `closeup`, `torch_closeup`: only with `--closeup`.
3. **Check where the flame is.** It uses the node with "flame" in its name (for example `flame_socket`). If it prints
   GUESSED, pass `--flame x,y,z`.

Checklist: does each material look like what it is (wood, iron, cloth) with nobody telling you? Is the shine right (matte
wood, dull iron)? Is the grain a believable size and running the right way? Any stretched, blurred or mirrored texture? Any
holes (a one-sided face pointing the wrong way is not drawn, as in Unreal)?

A shaft straight below its flame gets almost no direct light, because the light runs along it. That is real, and it will also
happen in the game. Do not "fix" it by painting the material paler.

Opens:
- `.glb`, and `.gltf` with its files beside it, including skinned models (shown in their rest pose).
- `.obj` with its `.mtl` and pictures in the same folder. An OBJ does not say which way is up: if it comes out lying down, add `--up z`.
  Its shine setting is an old style, so the roughness shown is approximate. "MISSING MATERIAL FILE" means the colours are unknown, not that the model is grey.

In code:
`import view_glb; view_glb.view(path, out, light="both")`.

## Limits of B
- **It is not Unreal.** The flame's strength and colour are fixed here and are not the game's settings, so a brightness that looks
  right here can be wrong there. The final look is judged in the game.
- No cast shadows. The light coming back off the room is a simple estimate. The flame you see is a stand-in shape.
- Not supported: `.fbx` (get or make a `.glb` of it), compressed geometry (Draco, meshopt; it says so
  and stops), KTX2/Basis textures, occlusion maps, special materials (glass, clear coat, cloth sheen: named in a `NOTE:`).
- Rest pose only: a part that an animation hides shows at full size (the example dragon's flame is a big orange ball in front of its head).
- Very dark materials turn reddish in the flame pictures. Judge their colour in the white-light ones.
- Fine texture can shimmer or speckle in the small far-off views. Judge the grain in a close-up.

# A. Shape check: the built-in renderer

A small numpy renderer draws an orthographic, flat-shaded view of the model. Use it after **every** change.

## Use it
| Need | Call |
|---|---|
| Quick 3-view PNG of the static model | `render(world_meshes(root), "preview.png")` (in `model_lib.py`; `run_pipeline.py ... model` writes `<name>_preview.png`) |
| One view as an array (for animation frames) | `render_view(wm, el, az, size, ctr, scale, ss=2)` (in `rig_lib.py`) |
| Meshes for the *current* pose | `posed_meshes(joints, world_mats(joints))` after setting joint rotations |

In the front view the character's left (+X) appears on the image's **right**.

Camera: `el` = elevation°, `az` = turntable angle° (0 ≈ front, ~90–110 ≈ side, ~200 ≈ back).
Good defaults: `el 14–20`, `az 35` (front 3/4), `105` (side), `200` (back).
**Fix the camera from the rest-pose bounds** so animation frames don't jitter:
```python
ctr = (allv.max(0) + allv.min(0)) / 2;  scale = size * 0.47 / (height / 2)
```

## What it does (so you can trust or change it)
1. Rotate vertices by turntable then elevation; orthographic projection to pixels.
2. Per triangle: back-face cull, barycentric fill, **z-buffer**.
3. Lambert shading, fixed light `(0.4, 0.7, 0.6)`, ambient 0.30, small sky term;
   colour = material base colour × light.
4. `render_view` renders at **2× and box-downsamples** (antialiasing), draws a soft
   ground-shadow ellipse and a vertical-gradient background.
5. Static `render()` writes the PNG itself with `zlib` (no Pillow needed); the animation
   path returns a uint8 array and Pillow saves it.

Cost: well under a second per view at 420 px; 96 renders ≈ 25 s.

## Look at it — checklist
View all three angles and say in words what you see before touching numbers:
silhouette/proportions, stance, limbs clipping, parts floating or missing, prop orientation,
feet on the ground, ears/tail/appendages sensible. Then run the measurements in 04.

## Limits of A
Orthographic, untextured, one light, no specular. It is a *shape* check, not a look-dev
render. For the look, use B. Palette/encoding artefacts appear only in the GIF stage (07).
