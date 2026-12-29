#!/usr/bin/env python3
"""view_glb.py <model.glb|.gltf|.obj> <OUT folder> [options]   look at any finished glTF or OBJ model. Python only (numpy + Pillow).

Draws textures, shine (roughness / metal), normal maps, glow and see-through parts, in perspective, and saves PNGs to open with Read.

  --light studio|torch|both   studio = even white light: front, side, back, threequarter, contact_sheet (8 angles)
                              torch  = dark room, one warm flame, a plain grey wall behind (the -Z side): torch_*.png
                              default: studio
  --flame x,y,z               where the flame is, in the model's own units. Default: a node with "flame" in its name, else just above the top
  --closeup x,y,z,r           also save a close view of the ball of radius r around x,y,z (closeup.png / torch_closeup.png)
  --wall-gap d                distance from the model's back to the wall (default 0: touching). --no-wall leaves the wall out
  --exposure e                torch pictures only: brightness multiplier (default 1). Leave it alone when comparing two models
  --up z                      for a model that comes out lying on its back (an OBJ does not say which way is up; default y)
  --size px                   picture size (default 640)

It prints what is in the file: size, triangles, every material and its textures. Read that first: a material with "no textures" is one plain colour.
As a library: view(path, out, light="both", ...) returns the list of files written. See 03_preview_rendering.md for limits."""
import argparse, base64, io, json, math, os, struct, sys, urllib.parse
import numpy as np
from PIL import Image, ImageDraw, ImageFont

CT = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
HANDLED = {"KHR_texture_transform", "KHR_materials_unlit", "KHR_materials_emissive_strength", "KHR_mesh_quantization"}
WARM = np.array([1.0, 0.50, 0.18])                       # flame colour, linear RGB

def to_linear(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def to_srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def filmic(x): return np.clip(x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)

# ------------------------------------------------------------------ reading the file
class Model:
    """Triangles in world space: pos, nrm (T,3,3), uv (T,3,2 sets,2), col (T,3,4), mat (T,). mats: list of dicts. nodes: name -> position."""
    def __init__(self, path):
        self.path = path; self.dir = os.path.realpath(os.path.dirname(os.path.abspath(path))); self.notes = []
        if path.lower().endswith(".obj"): self.nodes = {}; self._obj(); return
        raw = open(path, "rb").read(); self.bin = None
        if raw[:4] == b"glTF":
            if struct.unpack_from("<I", raw, 4)[0] != 2: raise ValueError("only glTF version 2 is supported")
            off = 12; js = None
            while off + 8 <= len(raw):
                n, kind = struct.unpack_from("<II", raw, off); body = raw[off + 8:off + 8 + n]; off += 8 + n
                if kind == 0x4E4F534A: js = body
                elif kind == 0x004E4942 and self.bin is None: self.bin = body
            self.g = json.loads(js)
        else: self.g = json.loads(raw.decode("utf-8-sig"))
        g = self.g
        for e in g.get("extensionsUsed", []):
            if e not in HANDLED: self.notes.append(f"extension {e} is ignored" + (" although the file REQUIRES it" if e in g.get("extensionsRequired", []) else ""))
        for e in ("KHR_draco_mesh_compression", "EXT_meshopt_compression"):
            if e in g.get("extensionsRequired", []): raise ValueError(f"{e}: compressed geometry is not supported, export without compression")
        self.bufs = {}; self.images = {}
        self.mats = [self._material(m) for m in g.get("materials", [])]
        self.mats.append(self._material({"name": "(no material)"}))
        self._triangles()

    def _uri(self, uri):
        if uri.startswith("data:"): return base64.b64decode(uri.split(",", 1)[1])
        p = os.path.realpath(os.path.join(self.dir, urllib.parse.unquote(uri)))
        if os.path.commonpath([p, self.dir]) != self.dir: raise ValueError(f"file outside the model's folder refused: {uri}")
        return open(p, "rb").read()

    def _buf(self, i):
        if i not in self.bufs:
            b = self.g["buffers"][i]; self.bufs[i] = self._uri(b["uri"]) if "uri" in b else self.bin
        return self.bufs[i]

    def _acc(self, i):
        a = self.g["accessors"][i]; n = NC[a["type"]]; dt = np.dtype(CT[a["componentType"]])
        if "sparse" in a: raise ValueError("sparse accessors are not supported")
        if "bufferView" not in a: return np.zeros((a["count"], n))
        v = self.g["bufferViews"][a["bufferView"]]; off = v.get("byteOffset", 0) + a.get("byteOffset", 0); step = v.get("byteStride", 0) or dt.itemsize * n
        out = np.ndarray((a["count"], n), dt, self._buf(v["buffer"]), off, (step, dt.itemsize)).copy()
        if a.get("normalized"): out = np.maximum(out / float(np.iinfo(dt).max), -1.0)
        return out

    def _texture(self, ref, srgb):
        """-> dict(px float (h,w,4), set, wrap, xf) or None if it cannot be read (noted)."""
        if not ref: return None
        t = self.g["textures"][ref["index"]]; src = t.get("source")
        if src is None: self.notes.append("a texture has no PNG/JPG source and is ignored"); return None
        if (src, srgb) not in self.images:
            im = self.g["images"][src]
            try:
                if "uri" in im: data = self._uri(im["uri"])
                else:
                    v = self.g["bufferViews"][im["bufferView"]]; o = v.get("byteOffset", 0); data = self._buf(v["buffer"])[o:o + v["byteLength"]]
                px = np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"), np.float32) / 255
                if srgb: px = np.concatenate([to_linear(px[..., :3]), px[..., 3:]], -1).astype(np.float32)
            except Exception as e:
                self.notes.append(f"MISSING TEXTURE {im.get('name') or im.get('uri', src)}: {e}"); px = None
            self.images[src, srgb] = px
        px = self.images[src, srgb]
        if px is None: return None
        s = self.g["samplers"][t["sampler"]] if "sampler" in t else {}
        x = ref.get("extensions", {}).get("KHR_texture_transform", {})
        st = x.get("texCoord", ref.get("texCoord", 0))
        if st > 1: self.notes.append(f"UV set {st} is not supported, set 0 used"); st = 0
        return dict(px=px, set=st, wrap=(s.get("wrapS", 10497), s.get("wrapT", 10497)), scale=ref.get("scale", 1.0),
                    xf=(x.get("offset", (0, 0)), x.get("rotation", 0.0), x.get("scale", (1, 1))) if x else None)

    def _material(self, m):
        p = m.get("pbrMetallicRoughness", {}); ex = m.get("extensions", {})
        return dict(name=m.get("name", "(unnamed)"), base=np.array(p.get("baseColorFactor", (1, 1, 1, 1)), float), rough=p.get("roughnessFactor", 1.0),
                    metal=p.get("metallicFactor", 1.0 if m.keys() - {"name"} else 0.0), t_base=self._texture(p.get("baseColorTexture"), True), t_mr=self._texture(p.get("metallicRoughnessTexture"), False),
                    t_nrm=self._texture(m.get("normalTexture"), False), t_emi=self._texture(m.get("emissiveTexture"), True),
                    emi=np.array(m.get("emissiveFactor", (0, 0, 0)), float) * ex.get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.0),
                    mode=m.get("alphaMode", "OPAQUE"), cut=m.get("alphaCutoff", 0.5), two=m.get("doubleSided", False), unlit="KHR_materials_unlit" in ex)

    def _triangles(self):
        g = self.g; nodes = g.get("nodes", []); world = {}
        def local(n):
            if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
            x, y, z, w = n.get("rotation", (0, 0, 0, 1)); M = np.eye(4)
            M[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]) * np.array(n.get("scale", (1, 1, 1)))
            M[:3, 3] = n.get("translation", (0, 0, 0)); return M
        kids = {c for n in nodes for c in n.get("children", [])}
        roots = g["scenes"][g.get("scene", 0)].get("nodes", []) if g.get("scenes") else [i for i in range(len(nodes)) if i not in kids]
        todo = [(r, np.eye(4)) for r in roots]
        while todo:
            i, P = todo.pop()
            if i in world: continue
            world[i] = P @ local(nodes[i]); todo += [(c, world[i]) for c in nodes[i].get("children", [])]
        self.nodes = {nodes[i].get("name", f"node{i}"): M[:3, 3] for i, M in world.items()}
        P_, N_, U_, C_, M_ = [], [], [], [], []
        for i, M in world.items():
            n = nodes[i]
            if "mesh" not in n: continue
            for pr in g["meshes"][n["mesh"]]["primitives"]:
                mode = pr.get("mode", 4); at = pr["attributes"]
                if mode not in (4, 5, 6): self.notes.append("points/lines are not drawn"); continue
                if "KHR_draco_mesh_compression" in pr.get("extensions", {}) and "bufferView" not in g["accessors"][at["POSITION"]]: raise ValueError("Draco-compressed geometry is not supported")
                v = self._acc(at["POSITION"]).astype(float); k = len(v)
                idx = self._acc(pr["indices"]).reshape(-1).astype(np.int64) if "indices" in pr else np.arange(k)
                if mode == 4: f = idx[:len(idx) // 3 * 3].reshape(-1, 3)
                elif mode == 5: f = np.stack([idx[:-2], idx[1:-1], idx[2:]], 1); f[1::2] = f[1::2][:, [1, 0, 2]]
                else: f = np.stack([np.full(len(idx) - 2, idx[0]), idx[1:-1], idx[2:]], 1)
                nr = self._acc(at["NORMAL"]).astype(float) if "NORMAL" in at else None
                if "skin" in n and "JOINTS_0" in at:                                     # rest pose of a skinned model
                    sk = g["skins"][n["skin"]]; J = np.stack([world.get(j, np.eye(4)) for j in sk["joints"]])
                    if "inverseBindMatrices" in sk: J = J @ self._acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
                    w = self._acc(at["WEIGHTS_0"]).astype(float); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
                    X = np.einsum("vk,vkab->vab", w, J[self._acc(at["JOINTS_0"]).astype(int)])
                else: X = np.broadcast_to(M, (k, 4, 4))
                A = X[:, :3, :3]; v = np.einsum("vab,vb->va", A, v) + X[:, :3, 3]
                det = np.linalg.det(A); flip = det[f[:, 0]] < 0; f[flip] = f[flip][:, [0, 2, 1]]
                tri = v[f]; face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
                if nr is not None: nt = unit(np.einsum("vba,vb->va", np.linalg.pinv(A), nr))[f]
                else: nt = np.repeat(unit(face)[:, None], 3, 1)
                uv = np.zeros((k, 2, 2))
                for s in (0, 1):
                    if f"TEXCOORD_{s}" in at: uv[:, s] = self._acc(at[f"TEXCOORD_{s}"])
                c = np.ones((k, 4))
                if "COLOR_0" in at:
                    q = self._acc(at["COLOR_0"]).astype(float); c[:, :q.shape[1]] = q
                mi = pr.get("material", len(self.mats) - 1); mt = self.mats[mi]
                if "TEXCOORD_0" not in at and any(mt[x] for x in ("t_base", "t_mr", "t_nrm", "t_emi")): self.notes.append(f"material {mt['name']} has textures but the mesh has no UVs: they cannot show")
                ok = np.linalg.norm(face, axis=1) > 0
                P_.append(tri[ok]); N_.append(nt[ok]); U_.append(uv[f][ok]); C_.append(c[f][ok]); M_.append(np.full(int(ok.sum()), mi))
        if not P_ or not sum(map(len, P_)): raise ValueError("no triangles to draw in this file")
        self.pos, self.nrm, self.uv, self.col, self.mat = (np.concatenate(x) for x in (P_, N_, U_, C_, M_)); self._bounds()

    def _bounds(self): self.lo, self.hi = self.pos.reshape(-1, 3).min(0), self.pos.reshape(-1, 3).max(0)

    def z_up(self):
        """Turn a Z-up model upright."""
        M = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]]); self.pos = self.pos @ M.T; self.nrm = self.nrm @ M.T; self.nodes = {k: M @ v for k, v in self.nodes.items()}; self._bounds()

    # -------------------------------------------------------------- Wavefront OBJ + MTL
    def _near(self, name):
        """A file named in an OBJ/MTL, looked for only in the model's own folder (saved paths are often from the author's computer)."""
        name = name.strip().strip('"').replace("\\", "/")
        for rel in (name, os.path.basename(name)):
            q = os.path.realpath(os.path.join(self.dir, rel))
            if os.path.commonpath([q, self.dir]) != self.dir: continue
            if os.path.isfile(q): return q
            d, b = os.path.split(q)
            if os.path.isdir(d):
                for f in os.listdir(d):
                    if f.lower() == b.lower() and os.path.isfile(os.path.join(d, f)): return os.path.join(d, f)
        return None

    def _map(self, args, srgb):
        """'[-s u v w] [-o u v w] [-bm n] file name.png' -> texture dict or None."""
        a = args.split(); off, sc, bm = (0, 0), (1, 1), 1.0
        num = lambda x: x.replace(".", "", 1).replace("-", "", 1).replace("e", "", 1).isdigit()
        while a and a[0].startswith("-") and len(a) > 1:
            o = a.pop(0); v = []
            while a and (num(a[0]) or a[0] in ("on", "off")) and len(a) > 1 and len(v) < 3: v.append(a.pop(0))
            if not v and len(a) > 1: a.pop(0)                                                   # an option with a word after it (-imfchan r)
            f = [float(x) for x in v if num(x)]
            if o == "-s" and f: sc = (f[0], f[1] if len(f) > 1 else 1)
            elif o == "-o" and f: off = (f[0], f[1] if len(f) > 1 else 0)
            elif o == "-bm" and f: bm = f[0]
        name = " ".join(a); q = self._near(name)
        if not q: self.notes.append(f"MISSING TEXTURE {name}: not in the model's folder"); return None
        try: px = np.asarray(Image.open(q).convert("RGBA"), np.float32) / 255
        except Exception as e: self.notes.append(f"MISSING TEXTURE {name}: {e}"); return None
        if srgb: px = np.concatenate([to_linear(px[..., :3]), px[..., 3:]], -1).astype(np.float32)
        return dict(px=px, set=0, wrap=(10497, 10497), scale=bm, xf=((off[0], 1 - sc[1] - off[1]), 0.0, sc) if (off, sc) != ((0, 0), (1, 1)) else None)   # v runs up in OBJ, down here

    def _mtl(self, path):
        out, cur = {}, None
        for ln in open(path, encoding="utf-8", errors="replace"):
            k, _, v = ln.strip().partition(" "); k = k.lower(); v = v.strip()
            if k == "newmtl": cur = out[v] = {}
            elif cur is not None and k and not k.startswith("#"): cur[k] = v
        res = {}
        for name, d in out.items():
            f = lambda k, n=1: [float(x) for x in (d[k].split() * 3)[:n]] if k in d and d[k].split()[0].lstrip("-").replace(".", "", 1)[:1].isdigit() else None
            m = self._material({"name": name}); m["metal"] = 0.0; m["rough"] = 0.8
            m["t_base"] = self._map(d["map_kd"], True) if "map_kd" in d else None
            m["base"][:3] = (1, 1, 1) if m["t_base"] else f("kd", 3) or (0.8, 0.8, 0.8)          # a picture replaces the plain colour, as Blender reads it
            if f("pr"): m["rough"] = f("pr")[0]
            elif f("ns"): m["rough"] = float(np.clip((2 / (max(f("ns")[0], 0) + 2)) ** 0.25, 0.05, 1)); self.notes.append("OBJ shine is an old-style number: roughness here is converted from it and is approximate")
            if f("pm"): m["metal"] = f("pm")[0]
            a = f("d")[0] if f("d") else 1 - f("tr")[0] if f("tr") else 1.0
            if a < 1: m["base"][3] = a; m["mode"] = "BLEND"
            if a == 0: self.notes.append(f"material {name} is marked fully see-through, so it cannot be seen")
            m["t_emi"] = self._map(d["map_ke"], True) if "map_ke" in d else None; m["emi"] = np.array(f("ke", 3) or ((1, 1, 1) if m["t_emi"] else (0, 0, 0)), float)
            pr, pm = (self._map(d[k], False) if k in d else None for k in ("map_pr", "map_pm"))
            if pr or pm:
                h, w = (pr or pm)["px"].shape[:2]; px = np.ones((h, w, 4), np.float32)
                if pr: px[..., 1] = pr["px"][..., 0]; m["rough"] = 1.0
                if pm: px[..., 2] = np.asarray(Image.fromarray((pm["px"][..., 0] * 255).astype(np.uint8)).resize((w, h)), np.float32) / 255; m["metal"] = 1.0
                m["t_mr"] = {**(pr or pm), "px": px}
            for k in ("norm", "map_kn", "map_bump", "bump"):
                if k in d:
                    t = self._map(d[k], False)
                    if t and (t["px"][..., 2].mean() > 0.7 and abs(t["px"][..., 0].mean() - 0.5) < 0.15): m["t_nrm"] = t
                    elif t: self.notes.append(f"material {name}: its bump picture is a grey height map, which is not drawn")
                    break
            for k in ("map_d", "map_ks", "map_ns", "refl", "disp"):
                if k in d: self.notes.append(f"material {name}: {k} is ignored")
            res[name] = m
        return res

    def _obj(self):
        V, C, VT, VN, F, names, lib = [], [], [], [], [], [None], {}; cur = 0; smooth = 0; buf = ""
        for ln in open(self.path, encoding="utf-8", errors="replace"):
            ln = buf + ln.rstrip("\r\n"); buf = ""
            if ln.endswith("\\"): buf = ln[:-1] + " "; continue
            a = ln.split()
            if not a or a[0][0] == "#": continue
            k = a[0]
            if k == "v": V.append([float(x) for x in a[1:4]]); C.append([float(x) for x in a[4:7]] if len(a) == 7 else (1, 1, 1))
            elif k == "vt": VT.append((float(a[1]), 1 - float(a[2]) if len(a) > 2 else 0.0))
            elif k == "vn": VN.append([float(x) for x in a[1:4]])
            elif k == "f":
                c = []
                for q in a[1:]:
                    i = (q.split("/") + ["", ""])[:3]; c.append([(int(x) - 1 if int(x) > 0 else int(x) + n) if x else -1 for x, n in zip(i, (len(V), len(VT), len(VN)))])
                F += [(c[0], c[i], c[i + 1], cur, smooth) for i in range(1, len(c) - 1)]
            elif k == "usemtl":
                n = ln.split(None, 1)[1].strip() if len(a) > 1 else None
                if n not in names: names.append(n)
                cur = names.index(n)
            elif k == "s": smooth = 0 if a[1:] in ([], ["off"], ["0"]) else 1
            elif k == "mtllib":
                rest = ln.split(None, 1)[1].strip() if len(a) > 1 else ""; q = self._near(rest)
                for w in ([rest] if q else a[1:]):
                    q = self._near(w)
                    if q: lib.update(self._mtl(q))
                    else: self.notes.append(f"MISSING MATERIAL FILE {w}: colours and textures are unknown, everything is grey")
        if not F: raise ValueError("no triangles to draw in this file")
        self.mats = []
        for n in names:
            m = lib.get(n) or self._material({"name": n or "(no material)"})
            if n and n not in lib and lib: self.notes.append(f"material {n} is not in the material file: shown grey")
            if n not in lib: m["base"][:3] = 0.6; m["metal"] = 0.0; m["rough"] = 0.8
            self.mats.append(m)
        ix = np.array([[p for p in f[:3]] for f in F]); self.mat = np.array([f[3] for f in F]); sm = np.array([f[4] for f in F], bool)
        V, C = np.array(V, float), np.array(C, float); vi = ix[..., 0]
        if vi.min() < 0 or vi.max() >= len(V): raise ValueError("a face points at a corner that does not exist")
        self.pos = V[vi]; self.col = np.concatenate([C[vi], np.ones((*vi.shape, 1))], -1); face = np.cross(self.pos[:, 1] - self.pos[:, 0], self.pos[:, 2] - self.pos[:, 0])
        self.uv = np.zeros((len(F), 3, 2, 2)); has = (ix[..., 1] >= 0).all(1)
        if VT: self.uv[has, :, 0] = np.array(VT)[ix[has][..., 1]]
        if not has.all() and any(self.mats[i]["t_base"] for i in np.unique(self.mat[~has])): self.notes.append("some textured faces have no UVs: their texture cannot show")
        self.nrm = np.repeat(unit(face)[:, None], 3, 1); has = (ix[..., 2] >= 0).all(1)
        if sm.any():
            acc = np.zeros_like(V); np.add.at(acc, vi[sm].reshape(-1), np.repeat(face[sm], 3, 0)); self.nrm[sm] = unit(acc)[vi[sm]]
        if VN: self.nrm[has] = unit(np.array(VN, float))[ix[has][..., 2]]
        ok = np.linalg.norm(face, axis=1) > 0
        if not ok.any(): raise ValueError("no triangles to draw in this file")
        self.pos, self.nrm, self.uv, self.col, self.mat = (x[ok] for x in (self.pos, self.nrm, self.uv, self.col, self.mat)); self._bounds()

    def report(self):
        d = self.hi - self.lo; out = [f"{os.path.basename(self.path)}: {len(self.pos)} triangles, size x {d[0]:.4g}  y {d[1]:.4g}  z {d[2]:.4g}, from {self.lo.round(4).tolist()} to {self.hi.round(4).tolist()}"]
        for i in np.unique(self.mat):
            m = self.mats[i]; tx = [f"{lab} {m[k]['px'].shape[1]}x{m[k]['px'].shape[0]}" for k, lab in (("t_base", "colour"), ("t_mr", "roughness/metal"), ("t_nrm", "normal"), ("t_emi", "glow")) if m[k]]
            out.append(f"  material {m['name']}: colour {to_srgb(m['base'][:3]).round(2).tolist()} (sRGB) roughness {m['rough']:.2f} metal {m['metal']:.2f} {m['mode'].lower()}{' two-sided' if m['two'] else ''}; " + (", ".join(tx) if tx else "no textures (one plain colour)"))
        return "\n".join(out + ["  NOTE: " + n for n in dict.fromkeys(self.notes)])

# ------------------------------------------------------------------ drawing
def sample(t, uv):
    """Bilinear texture lookup. uv (n,2 sets,2) -> (n,4)."""
    u = uv[:, t["set"]]
    if t["xf"]:
        (ox, oy), r, (sx, sy) = t["xf"]; a, b = u[:, 0] * sx, u[:, 1] * sy; c, s = math.cos(r), math.sin(r)
        u = np.stack([c * a + s * b + ox, -s * a + c * b + oy], 1)
    h, w = t["px"].shape[:2]
    def wrap(i, n, mode):
        if mode == 33071: return np.clip(i, 0, n - 1)
        if mode == 33648: i = i % (2 * n); return np.where(i < n, i, 2 * n - 1 - i)
        return i % n
    x, y = u[:, 0] * w - 0.5, u[:, 1] * h - 0.5; x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    X0, X1, Y0, Y1 = wrap(x0, w, t["wrap"][0]), wrap(x0 + 1, w, t["wrap"][0]), wrap(y0, h, t["wrap"][1]), wrap(y0 + 1, h, t["wrap"][1]); p = t["px"]
    return (p[Y0, X0] * (1 - fx) + p[Y0, X1] * fx) * (1 - fy) + (p[Y1, X0] * (1 - fx) + p[Y1, X1] * fx) * fy

def shade(m, P, N, uv, col, tan, bit, eye, lights, ambient):
    """Light a set of points of one material. Returns linear rgb (n,3) and alpha (n,)."""
    base = m["base"] * col
    if m["t_base"]: base = base * sample(m["t_base"], uv)
    a = base[:, 3]; rgb = base[:, :3]
    if m["unlit"]: return rgb, a
    rough = np.full(len(P), m["rough"]); metal = np.full(len(P), m["metal"])
    if m["t_mr"]: q = sample(m["t_mr"], uv); rough = rough * q[:, 1]; metal = metal * q[:, 2]
    V = unit(eye - P); N = unit(N)
    if m["t_nrm"]:
        q = sample(m["t_nrm"], uv)[:, :3] * 2 - 1; q[:, :2] *= m["t_nrm"]["scale"]
        T = unit(tan - N * (tan * N).sum(1, keepdims=True)); B = np.cross(N, T); B *= np.where((B * bit).sum(1, keepdims=True) < 0, -1, 1)
        N = unit(T * q[:, :1] + B * q[:, 1:2] + N * q[:, 2:])
    nv = np.clip((N * V).sum(1), 1e-3, 1); al = np.clip(rough, 0.045, 1) ** 2
    F0 = 0.04 * (1 - metal[:, None]) + rgb * metal[:, None]; dif = rgb * (1 - metal[:, None])
    up = N[:, 1:2] * 0.5 + 0.5; out = (ambient[1] * (1 - up) + ambient[0] * up) * dif
    R = 2 * (N * V).sum(1, keepdims=True) * N - V; ru = R[:, 1:2] * 0.5 + 0.5
    q = np.minimum((1 - rough) ** 2, 2 ** (-9.28 * nv)) * (1 - rough) + 0.0425 - 0.0275 * rough    # surroundings seen in the surface (Karis' fit, as used by Unreal mobile)
    env = F0 * (-1.04 * q + 1.04 - 0.572 * rough)[:, None] + (1.04 * q - 0.04 + 0.022 * rough)[:, None]
    out = out + (ambient[1] * (1 - ru) + ambient[0] * ru) * np.clip(env, 0, 1)
    for kind, where, power in lights:
        if kind == "bounce":                                                                     # flame light coming back off the room, from everywhere
            pos, r2 = where; out = out + dif * power / np.maximum(((pos - P) ** 2).sum(1, keepdims=True), r2); continue
        if kind == "sun": L = np.broadcast_to(unit(np.asarray(where, float)), P.shape); E = np.broadcast_to(power, P.shape)
        else:
            pos, r2 = where; d = pos - P; dd = (d * d).sum(1, keepdims=True); L = d / np.sqrt(np.maximum(dd, 1e-12)); E = power / np.maximum(dd, r2)
        nl = np.clip((N * L).sum(1), 0, 1); H = unit(L + V); nh = np.clip((N * H).sum(1), 0, 1); vh = np.clip((V * H).sum(1), 0, 1)
        D = al ** 2 / (math.pi * (nh ** 2 * (al ** 2 - 1) + 1) ** 2)
        G = 0.5 / np.maximum(nl * np.sqrt(nv ** 2 * (1 - al ** 2) + al ** 2) + nv * np.sqrt(nl ** 2 * (1 - al ** 2) + al ** 2), 1e-6)
        F = F0 + (1 - F0) * ((1 - vh) ** 5)[:, None]
        out = out + ((1 - F) * dif / math.pi + F * (D * G)[:, None]) * E * nl[:, None]          # E: irradiance facing the light
    e = np.broadcast_to(m["emi"], rgb.shape)
    if m["t_emi"]: e = e * sample(m["t_emi"], uv)[:, :3]
    return out + e, a

FOV = math.radians(30)
def camera(az, el, centre, dist):
    """Same angles as the pipeline's other renderers: az 0 = front (+Z), 105 = side, 180 = back."""
    a, e = math.radians(az), math.radians(el); back = np.array([-math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    right = np.array([math.cos(a), 0, math.sin(a)]); return centre + back * dist, np.stack([right, np.cross(back, right), back])

def fit_distance(pts, centre, angles, margin=0.90):
    lim = math.tan(FOV / 2) * margin; best = 0
    for az, el in angles:
        _, R = camera(az, el, centre, 0); q = (pts - centre) @ R.T
        best = max(best, float((np.maximum(np.abs(q[:, 0]), np.abs(q[:, 1])) / lim + q[:, 2]).max()))
    return best

def draw(mats, tris, eye, R, size, lights, ambient, background, ss=2):
    """tris = (pos, nrm, uv, col, mat). Returns the linear picture (size*ss square) and its 1/depth buffer."""
    S = size * ss; foc = S / 2 / math.tan(FOV / 2); pos, nrm, uv, col, mat = tris
    e1, e2 = pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]; face = np.cross(e1, e2)
    TB = np.zeros((len(pos), 2, 3))                                                              # tangent, bitangent per triangle
    sets = np.array([m["t_nrm"]["set"] if m["t_nrm"] else 0 for m in mats])[mat]; u = uv[np.arange(len(uv)), :, sets]
    a, b = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; k = np.where(np.abs(det) > 1e-14, 1 / np.where(det == 0, 1, det), 0)[:, None]
    TB[:, 0] = (e1 * b[:, 1:] - e2 * a[:, 1:]) * k; TB[:, 1] = -(e2 * a[:, :1] - e1 * b[:, :1]) * k       # glTF: green points against +V in image space
    two = np.array([m["two"] for m in mats])[mat]; front = (face * (eye - pos[:, 0])).sum(1) > 0
    keep = np.flatnonzero(front | two); cam = (pos - eye) @ R.T; near = 1e-3 * np.linalg.norm(eye - pos.reshape(-1, 3).mean(0))
    zb = np.zeros((S, S)); ids = np.full((S, S), -1, np.int64); W = np.zeros((S, S, 3)); blend = []
    def fragments(t):
        """Pixels of triangle t: row slice, col slice, inside mask, 1/depth, barycentric weights on the original triangle."""
        poly = [(cam[t, i], np.eye(3)[i]) for i in range(3)]
        if (cam[t, :, 2] > -near).any():                                                         # cut at the camera plane
            cut = []
            for i in range(3):
                (p, w), (q, v) = poly[i], poly[(i + 1) % 3]; dp, dq = -near - p[2], -near - q[2]
                if dp >= 0: cut.append((p, w))
                if (dp >= 0) != (dq >= 0): s = dp / (dp - dq); cut.append((p + (q - p) * s, w + (v - w) * s))
            poly = cut
        for i in range(1, len(poly) - 1):
            tri = (poly[0], poly[i], poly[i + 1]); c = np.array([p for p, _ in tri]); B = np.array([w for _, w in tri]); iz = -1 / c[:, 2]
            x, y = S / 2 + c[:, 0] * iz * foc, S / 2 - c[:, 1] * iz * foc; area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if abs(area) < 1e-9: continue
            x0, x1, y0, y1 = max(int(math.floor(x.min())), 0), min(int(x.max()) + 1, S), max(int(math.floor(y.min())), 0), min(int(y.max()) + 1, S)
            if x0 >= x1 or y0 >= y1: continue
            X = np.arange(x0, x1) + 0.5; Y = (np.arange(y0, y1) + 0.5)[:, None]
            w0 = ((x[1] - X) * (y[2] - Y) - (x[2] - X) * (y[1] - Y)) / area; w1 = ((x[2] - X) * (y[0] - Y) - (x[0] - X) * (y[2] - Y)) / area; w2 = 1 - w0 - w1
            ins = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9)
            if not ins.any(): continue
            w = np.stack([w0 * iz[0], w1 * iz[1], w2 * iz[2]], -1); d = w.sum(-1)
            yield slice(y0, y1), slice(x0, x1), ins, d, (w / np.where(d == 0, 1, d)[..., None]) @ B
    def points(t, w):
        ix = np.broadcast_to(t, len(w)); mix = lambda A: np.einsum("nk,nk...->n...", w, A[ix])
        N = mix(nrm); N = np.where(front[ix][:, None], N, -N)
        return mix(pos), N, mix(uv), mix(col), TB[ix, 0], TB[ix, 1]
    for t in keep:
        m = mats[mat[t]]
        if m["mode"] == "BLEND": blend.append(t); continue
        for ys, xs, ins, d, w in fragments(t):
            ok = ins & (d > zb[ys, xs])
            if m["mode"] == "MASK" and ok.any():
                al = m["base"][3] * (w[ok] @ col[t, :, 3]);
                if m["t_base"]: al = al * sample(m["t_base"], np.einsum("nk,kab->nab", w[ok], uv[t]))[:, 3]
                ok[ok] = al >= m["cut"]
            zb[ys, xs][ok] = d[ok]; ids[ys, xs][ok] = t; W[ys, xs][ok] = w[ok]
    img = np.empty((S, S, 3)); img[:] = background
    hit = np.argwhere(ids >= 0); tid = ids[hit[:, 0], hit[:, 1]]
    for i in np.unique(mat[tid]):
        sel = mat[tid] == i; h = hit[sel]; img[h[:, 0], h[:, 1]] = shade(mats[i], *points(tid[sel], W[h[:, 0], h[:, 1]]), eye, lights, ambient)[0]
    for t in sorted(blend, key=lambda t: cam[t, :, 2].mean()):                                    # see-through parts, far to near
        for ys, xs, ins, d, w in fragments(t):
            ok = ins & (d > zb[ys, xs])
            if ok.any():
                c, al = shade(mats[mat[t]], *points(t, w[ok]), eye, lights, ambient); al = np.clip(al, 0, 1)[:, None]; reg = img[ys, xs]; reg[ok] = reg[ok] * (1 - al) + c * al
    return img, zb

def finish(img, ss, film):
    c = filmic(img) if film else np.clip(img, 0, 1); S = c.shape[0] // ss                         # tone first, then average: clean bright edges
    return Image.fromarray((to_srgb(c.reshape(S, ss, S, ss, 3).mean((1, 3))) * 255 + 0.5).astype(np.uint8))

def label(im, text):
    d = ImageDraw.Draw(im)
    try: f = ImageFont.load_default(size=max(12, im.width // 40))
    except TypeError: f = ImageFont.load_default()
    d.text((8, 6), text, fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0)); return im

# ------------------------------------------------------------------ the pictures
STUDIO = {"front": (0, 8), "side": (105, 10), "back": (180, 10), "threequarter": (35, 16)}
TORCH = {"torch_front": (0, 4), "torch_threequarter": (35, 8), "torch_side": (75, 6), "torch_below": (20, -25)}

def view(path, out, light="studio", flame=None, closeup=None, wall=True, wall_gap=0.0, exposure=1.0, size=640, up="y"):
    m = Model(path)
    if up == "z": m.z_up()
    print(m.report()); os.makedirs(out, exist_ok=True); files = []
    tris = (m.pos, m.nrm, m.uv, m.col, m.mat); pts = m.pos.reshape(-1, 3); ctr = (m.lo + m.hi) / 2; L = float((m.hi - m.lo).max())
    near_pts = None
    if closeup is not None:
        c = np.array(closeup[:3], float); r = float(closeup[3]); near_pts = (c, r / (math.sin(FOV / 2) * 0.95))
    def save(im, name): p = os.path.join(out, name + ".png"); im.save(p); files.append(p)
    if light in ("studio", "both"):
        lights = [("sun", (0.45, 0.75, 0.6), np.full(3, 2.2)), ("sun", (-0.7, 0.3, 0.3), np.full(3, 0.6)), ("sun", (0, 0.3, -1), np.full(3, 0.4))]
        amb = (np.full(3, 0.38), np.full(3, 0.24)); bg = to_linear(np.array([0.32, 0.34, 0.38]))
        sheet = [(45 * i, 14) for i in range(8)]; D = fit_distance(pts, ctr, list(STUDIO.values()) + sheet)
        def shot(az, el, px, c=ctr, d=D): e, R = camera(az, el, c, d); return finish(draw(m.mats, tris, e, R, px, lights, amb, bg)[0], 2, False)
        for n, (az, el) in STUDIO.items(): save(label(shot(az, el, size), n), n)
        q = size // 2; im = Image.new("RGB", (q * 4, q * 2))
        for i, (az, el) in enumerate(sheet): im.paste(label(shot(az, el, q), f"{az} deg"), (i % 4 * q, i // 4 * q))
        save(im, "contact_sheet")
        if near_pts: save(label(shot(30, 10, size, *near_pts), "closeup"), "closeup")
    if light in ("torch", "both"):
        src = "given"
        if flame is None:
            hit = [(n, p) for n, p in m.nodes.items() if "flame" in n.lower()]
            if hit: flame, src = hit[0][1], f"node '{hit[0][0]}'"
            else: flame, src = np.array([ctr[0], m.hi[1] + 0.06 * L, ctr[2]]), "GUESSED just above the top: pass --flame if that is wrong"
        flame = np.array(flame, float); print(f"  flame at {flame.round(4).tolist()} ({src})")
        E = WARM * 0.45 * L * L * exposure; lights = [("point", (flame, (0.10 * L) ** 2), E), ("bounce", (flame, (0.30 * L) ** 2), E * 0.10)]; amb = (np.array([0.010, 0.010, 0.012]) * exposure,) * 2; mats, T = m.mats, tris
        if wall:
            z = m.lo[2] - wall_gap; w = 4 * L; x, y = ctr[0], ctr[1]; P = np.array([[x-w, y-w, z], [x+w, y-w, z], [x+w, y+w, z], [x-w, y+w, z]])[[[0, 1, 2], [0, 2, 3]]]
            stone = m._material({"name": "wall", "pbrMetallicRoughness": {"baseColorFactor": [0.12, 0.12, 0.12, 1], "metallicFactor": 0, "roughnessFactor": 0.9}}); mats = m.mats + [stone]
            T = tuple(np.concatenate(p) for p in zip(tris, (P, np.tile([0.0, 0, 1], (2, 3, 1)), np.zeros((2, 3, 2, 2)), np.ones((2, 3, 4)), np.full(2, len(m.mats)))))
        P2 = np.vstack([pts, flame + np.array([[0, 0.1 * L, 0]])]); c2 = (P2.min(0) + P2.max(0)) / 2; D = fit_distance(P2, c2, TORCH.values(), 0.8)
        def lit(az, el, c=c2, d=D):
            e, R = camera(az, el, c, d); img, zb = draw(mats, T, e, R, size, lights, amb, np.zeros(3)); S = size * 2; foc = S / 2 / math.tan(FOV / 2)
            top = flame + np.array([0, 0.09 * L, 0]); q = (np.stack([flame, top]) - e) @ R.T                 # stand-in flame: a soft glowing drop, hidden behind the model where it should be
            if (q[:, 2] < 0).all():
                iz = -1 / q[:, 2]; x, y = S / 2 + q[:, 0] * iz * foc, S / 2 - q[:, 1] * iz * foc; w = 0.028 * L * iz[0] * foc; Y, X = np.mgrid[0:S, 0:S] + 0.5
                ax = np.array([x[1] - x[0], y[1] - y[0]]); n2 = max(float(ax @ ax), 1e-6); s = np.clip(((X - x[0]) * ax[0] + (Y - y[0]) * ax[1]) / n2, 0, 1)
                r = np.hypot(X - x[0] - s * ax[0], Y - y[0] - s * ax[1]) / (w * (1 - 0.8 * s)); g = np.exp(-r ** 2 * 1.5) * np.clip((1 / np.maximum(zb, 1e-9) - 1 / iz[0]) / (0.03 * L) + 1, 0, 1); img = img + g[..., None] * np.array([6.0, 2.2, 0.45])
            return finish(img, 2, True)
        for n, (az, el) in TORCH.items(): save(label(lit(az, el), n + "  (flame shape is a stand-in)"), n)
        if near_pts: save(label(lit(30, 8, *near_pts), "torch_closeup  (flame shape is a stand-in)"), "torch_closeup")
    return files

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); vec = lambda n: lambda s: (lambda v: v if len(v) == n else (_ for _ in ()).throw(argparse.ArgumentTypeError(f"needs {n} numbers")))([float(x) for x in s.split(",")])
    a.add_argument("model"); a.add_argument("out"); a.add_argument("--light", choices=("studio", "torch", "both"), default="studio"); a.add_argument("--flame", type=vec(3)); a.add_argument("--closeup", type=vec(4))
    a.add_argument("--wall-gap", type=float, default=0.0); a.add_argument("--no-wall", action="store_true"); a.add_argument("--exposure", type=float, default=1.0); a.add_argument("--size", type=int, default=640); a.add_argument("--up", choices=("y", "z"), default="y")
    o = a.parse_args()
    try: files = view(o.model, o.out, o.light, o.flame, o.closeup, not o.no_wall, o.wall_gap, o.exposure, o.size, o.up)
    except (ValueError, OSError, KeyError, IndexError, json.JSONDecodeError) as e: sys.exit(f"CANNOT VIEW {o.model}: {e}")
    print("\n".join(files))

if __name__ == "__main__":
    main()
