# Forma-Pipe reference

Merged from the three upstream documents in `upstream/` (where they differ, the more detailed
signature is kept). Z is up. Numbers are in the model unit, metres unless `units(...)` says otherwise.
The compact spec ships in the tool itself: `npx -y forma-3d spec` (about 485 tokens), and
`npx -y forma-3d spec --topic deform|curves|uv|remesh|scene` for the advanced topics.

## Command line

```bash
npx -y forma-3d eval [--strict] [--critique] [--scene] [--unit mm] \
    [--out FILE.glb|.obj|.stl|.3mf|.step|.blend] [--render FILE.png] [--draw FILE.svg] SCRIPT.forma
npx -y forma-3d spec [--topic NAME | --gbnf]
npx -y forma-3d lint --json SCRIPT.forma
npx -y forma-3d inspect MODEL.glb|.obj|.stl
```

- `--strict`: roll back on any error or non-watertight result (`WT!=ok` or `NM>0`).
- `--critique`: floating shells, paper-thin walls, grazing gaps, volumetric part interpenetration.
- `--scene`: export and render **all** named parts. Without it only the last-modified part is written.
- `--render` makes a four-view studio preview (Front, Right, Top, Iso); `--view` picks one of
  `quad|front|back|right|left|top|iso`.
- The script can also come from standard input (a here-document), but a committed file is the
  project's rule: every output regenerable from a script in the repo.

Reading the result: `OK [6.92ms] parts=1`, then per part `V` vertices, `F` faces, `WT` watertight,
`NM` non-manifold edges, `B` boundary edges, `g` genus (through-holes), `vol`, `bbox`, `size`,
and `tags`; a `diff:` line; and the answer to any `section(...)` or `clearance(...)` query.

## Statements

- `name = expr | op | op` (a pipeline can continue on the next line with `|`). The last assigned
  part is what a non-`--scene` run exports.
- Scalars: `m = 2.0`. In the MCP server they persist across `eval` calls.
- Macros: `def name(p1, p2=default) = expr`.
- Comprehensions: `[expr for i in range(n)]`, also `range(start, stop)` and `range(start, stop, step)`.
- Math: `+ - * / sqrt sin cos tan asin acos atan atan2 abs pi`.
- A name starting with `_` is a local helper: not in the scene, not exported.
- `del("name")` removes a named part.
- `units("mm")`: one of `m|cm|mm|um|in|ft` (default `m`). `.3mf` and `.step` carry the unit,
  `.glb` is scaled to metres, `.stl` and `.obj` have no unit field and keep model units.
  Command-line form: `--unit mm`.

## Primitives

Placement keywords on any primitive: `at=(x,y,z)` or `at=[(x,y,z), ...]` (a batch), `z0=Z` (rests the
bottom at Z; wins over the Z of `at`), `rot=(rx,ry,rz)`. Primitives are centred on the origin.

| Primitive | Notes |
|---|---|
| `box(sx, sy, sz, at=, z0=)` | axis-aligned box |
| `cyl(r, h, segs=32, axis=z, at=, z0=)` | `axis` is `x`, `y` or `z`, unquoted; `segs=6` puts vertices at `k*60` degrees (a hex nut or bolt head) |
| `cone(r0, r1, h, segs=32, axis=z)` | frustum |
| `pipe(r_out, r_in, h, segs=32, axis=z)` | hollow tube |
| `sphere(r, segs=32)`, `torus(R, r, segs=32)` | major radius `R`, tube radius `r` |
| `gear(teeth, module=1.0, h=1.0, pressure_angle=20, bore=0)` | involute spur gear, tooth 0 on `+X` |
| `revolve([(r,z), ...], segs=32)` | lathe profile around Z, closes to `r=0` |
| `extrude2d([(x,y), ...], z0=0, z1=1, holes=)` | closed polygon with optional holes |
| `loft([(z, [(x,y), ...]), ...], segs=24)` | smooth multi-section loft, `segs` 8 to 128 |
| `thread(r_minor, r_major, pitch, turns, segs=28)` | watertight helical thread, `segs` 12 to 96 |
| `arc_tube(center=(x,y,z), rx=, rz=, start=-90, end=90, r=0.08)` | arc sweep in the XZ plane (handles) |
| `tube([(x,y,z), ...], r=0.08, closed=false)` | pipe along a polyline |
| `sweep([(x,y), ...], [(x,y,z), ...], closed=false)` | profile along a path |
| `text3d("TEXT", height=0.5, depth=0.1)` | extruded vector text (`size=` also works) |
| `load("path.glb\|obj\|stl", yup=)` | import an existing mesh |

## Operations (`mesh | op(...)` or `op(mesh, ...)`)

- **Booleans:** `add(b, at=)`, `cut(b, at=)`, `intersect(b)`. A list in `at=[...]` runs as one fast batch.
- **Modelling:** `bevel(edges, w, segs=1)` with the selectors `vertical`, `top_rim`, `bottom_rim`,
  `outer_rim`, `sharp`, `all` (never guess edge numbers); `shell(t, open_top=true)`;
  `extrude(faces, d)`; `inset(faces, amt, depth=0)` (faces: `top`, `bottom`, `sides`, `all`);
  `subsurf(levels=1, crease=false)` (`crease=true` keeps sharp rims); `mirror(x|y|z)`;
  `pattern_linear(n, step=(dx,dy,dz))` or `array(n, step=)`; `pattern_radial(n, r=, axis=z)` or
  `radial(...)`; `decimate(ratio=0.5, faces=)`; `remesh(voxel_size=)`.
- **Placement:** `move(x,y,z)`, `rot(rx,ry,rz)` in degrees, `scale(sx,sy,sz)`,
  `align(x|y|z, min|center|max, val)`, `on(base, gap=0)` (rests on top of `base`), `align_z0(z)`.
- **Materials:** `mat("name", color=(r,g,b[,a]), metallic=0.0, roughness=0.5, alpha=1.0,
  emissive=(r,g,b), emissive_strength=1.0, transmission=0.0, ior=1.5, double_sided=false, faces=)`
  and `color(r,g,b[,a])`. Colours are display sRGB from 0 to 1 and are converted to linear in the
  `.glb`. Translucent: `alpha=0.25`. Refractive water or glass: `transmission=0.85, ior=1.33`.
  Glowing: `emissive=(1.0, 0.78, 0.45), emissive_strength=2.0`.

## Queries (answers appear in the result)

- `clearance(a, b)`: exact minimum distance between two parts, and whether they collide.
- `section(part, z)`: cross-section loop count, area, perimeter and bounds at height Z.
- `features(part)` (also `facts(part)`): planes, cylindrical bores and bosses with axis, radius and
  centre, symmetry and wall thickness.

## Advanced topics (`forma spec --topic NAME`)

`deform` (`solidify`, `deform("bend"|"twist"|"taper"|"curve"|"lattice", ...)`), `curves` (`bezier`,
`nurbs`, `sweep` with `scale_end` and `twist`), `uv` (`smooth(angle=35)`, `flat()`, `unwrap()`,
`decimate`), `remesh` (`remesh`, `bisect`), `scene` (multi-part export across formats).

## Export formats

`.glb` glTF 2.0, Y-up, PBR with UVs and transmission and emissive extensions. `.step` analytic
B-Rep (planes, cylinders, cones, spheres, tori kept exact), multi-solid with `--scene`. `.3mf` and
`.stl` for printing. `.obj` with one `o <name>` per part under `--scene`. `.svg` dimensioned
blueprint. `.blend` needs the Blender bridge and a local Blender.

## Not covered here

The grammar for constrained decoding (`forma spec --gbnf`), the HTTP microservice, the WASM and
edge-runtime embedding and the Python sandbox wrapper are described in `upstream/llms.txt` and
`upstream/AGENTS.md`. None of them is needed to make a game model.
