# Playbook 07: WGSL Shaders, Conformal Maps, Fractals & Media (`ManimGL 1.7.2 wgpu`)

ManimGL 1.7.2 `wgpu` compiles **pure WGSL (`*.wgsl`)** (`0` `.glsl` files remain; `ShaderWrapper` and `shader_folder` are deleted). This playbook covers verified custom WGSL `Mobject`s, GPU conformal UV remapping without custom shaders, built-in WGSL fractals, and `VideoMobject`/`Sprite` (`#2521`).

---

## 1. Custom WGSL `Mobject` Template (Verified on `wgpu 0.33.0`)

Derived directly from `_2024/holograms/diffraction.py` + `diffraction.wgsl` and verified live in headless Lavapipe Vulkan renders. **Three non-negotiable rules:**
1. Put `*COMMON_UNIFORMS` **first** in `uniform_block_dtype(...)`.
2. Any uniform array MUST have element width **`4`** (`vec4f`, std140 alignment — e.g. `("point_sources", 4, 32)`; width `3` raises `ValueError`).
3. If `data_dtype` omits `rgba`, you **MUST override `set_color` and `set_opacity`** via `self.set_uniform(...)` (otherwise `Mobject.init_colors()` crashes with `ValueError: no field of name rgba`), AND override **`interpolate()`** to preserve `self.uniforms["time"]` so `.animate` calls do not freeze shader clocks!

```python
from pathlib import Path
import numpy as np
from manim_cube_ext import *
from manimlib.renderer.uniform_block import COMMON_UNIFORMS, uniform_block_dtype

class WaveFieldQuad(Mobject):
    shader_file: str = str(Path(__file__).with_suffix(".wgsl"))
    data_dtype: np.dtype = np.dtype([("point", np.float32, (3,))])
    verts_per_record: int = 6
    uniform_dtype: np.dtype = uniform_block_dtype(
        *COMMON_UNIFORMS,
        ("color", 3),
        ("opacity", 1),
        ("time", 1),
        ("wave_number", 1),
        ("sources", 4, 8),  # Strictly 4-float stride! Read .xyz in WGSL
    )

    def __init__(self, wave_number: float = 3.2, **kwargs):
        super().__init__(**kwargs)
        sources = np.zeros((8, 4), dtype=np.float32)
        self.set_uniform(wave_number=wave_number, time=0.0, sources=sources)

    def init_data(self) -> None:
        super().init_data(length=4)
        self.data["point"] = np.array([UL, DL, UR, DR], dtype=np.float32) * 3.0

    def set_color(self, color=None, opacity=None, recurse=False):
        if color is not None:
            self.set_uniform(color=color_to_rgb(color))
        if opacity is not None:
            self.set_uniform(opacity=opacity)
        return self

    def set_opacity(self, opacity: float, recurse=False):
        self.set_uniform(opacity=opacity)
        return self

    def interpolate(self, m1, m2, alpha, path_func=straight_path):
        t = self.uniforms["time"]
        super().interpolate(m1, m2, alpha, path_func)
        self.set_uniform(time=t)
        return self

# Usage inside construct():
# wave = WaveFieldQuad(wave_number=3.2).set_color(TEAL_C, opacity=0.5).deactivate_depth_test()
# wave.add_updater(lambda m, dt: m.set_uniform(time=float(m.uniforms["time"]) + dt))
# self.add(wave)
```

### Companion `.wgsl` Boilerplate (`#INSERT` Preprocessor)
```wgsl
#INSERT mobject_uniforms.wgsl
#INSERT frame_uniforms.wgsl
#INSERT read_data.wgsl
#INSERT project_point.wgsl
#INSERT quad_corners.wgsl
#INSERT clip_test.wgsl

struct VertexOutput {
    @builtin(position) position: vec4f,
    @location(0) xyz_coords: vec3f,
    @location(1) clip_distances: vec4f,
};

@vertex
fn vs_main(@builtin(vertex_index) index: u32) -> VertexOutput {
    var out: VertexOutput;
    if (index >= VERTS_PER_QUAD) {
        out.position = vec4f(0.0, 0.0, 0.0, 1.0);
        return out;
    }
    let pt = read_vec3(quad_corner(index), DATA_OFFSET_point);
    let projection = project_point(pt);
    out.xyz_coords = pt;
    out.position = projection.position;
    out.clip_distances = projection.clip_distances;
    return out;
}

@fragment
fn fs_main(in: VertexOutput) -> @location(0) vec4f {
    clip_test(in.clip_distances);
    let r = length(in.xyz_coords.xy);
    let wave = 0.5 + 0.5 * cos(mob.wave_number * r - 4.0 * mob.time);
    return vec4f(mob.color * wave, mob.opacity);
}
```

### Inline Shader Patching (`replace_shader_code`)
- `mob.replace_shader_code(old_wgsl_regex, new_wgsl, code_target="fill" | "stroke")` works in `1.7.2` (PR `#2424`) and targets **WGSL syntax** (`vec4f`, `f32`, `mob.*`), never GLSL (`vec4`, `float`, `gl_FragColor`). Always specify `code_target` on `VMobject` so fill and stroke shaders compile cleanly.

---

## 2. Conformal Maps & `TexturedSurface.set_image_coords_by_uv_func` (`print_gallery`)

In `ManimGL 1.7.2`, you can build Escher Droste spirals and complex logarithms on GPU **without writing a single line of WGSL** (`_2026/print_gallery/exponential.py`):

```python
# Map an artwork texture into log-polar coordinates via GPU UV remapping (v runs 1 -> 0 top-to-bottom):
grid = TexturedSurface(Square3D(resolution=(81, 81)), image_path)
grid.set_shading(0, 0, 0)           # Crisp flat unlit artwork
grid.deactivate_depth_test()

def log_polar_uv(u: float, v: float) -> tuple[float, float]:
    # Example branch slice / conformal remap in [0, 1] x [0, 1]
    r = np.exp(-np.log(4.0) * (1.0 - v))
    theta = TAU * u
    return (0.5 + 0.45 * r * np.cos(theta), 0.5 + 0.45 * r * np.sin(theta))

grid.set_image_coords_by_uv_func(log_polar_uv)
# Or warp the mesh itself conformally in the complex plane:
# grid.apply_complex_function(np.exp)
```

### Standalone `apply_complex_between_planes` Helper (`_2026/print_gallery/exponential.py`)
```python
def apply_complex_between_planes(mob: Mobject, func, src_plane: ComplexPlane, trg_plane: ComplexPlane):
    """Map mob from src_plane coordinates through complex func into trg_plane."""
    mob.shift(-src_plane.get_origin())
    mob.scale(1.0 / src_plane.get_unit_size(), about_point=ORIGIN)
    mob.apply_complex_function(func)
    mob.scale(trg_plane.get_unit_size(), about_point=ORIGIN)
    mob.shift(trg_plane.get_origin())
    return mob
```
- **Procedural grids without external images:** Generate a crisp high-contrast PNG tile procedurally via `PIL`/`numpy` (or subdivide each square of `Square().get_grid(12, 12, buff=0)` via `sq.insert_n_curves(25)` before `apply_complex_function`; remember `ComplexPlane` supports `.prepare_for_nonlinear_transform()`, whereas `VGroup` does not!).

---

## 3. Built-In GPU Fractals & `VideoMobject` / `Sprite` (`#2521`)

- **Built-in WGSL fractals (`manimlib/mobject/fractals.py`):** Import `MandelbrotFractal(plane, n_steps=300)` and `NewtonFractal(plane, coefs=...)` directly from `manimlib` (never copy obsolete `_2021/` GLSL classes!).
- **`VideoMobject` & `Sprite` (`manimlib/mobject/types/video_mobject.py`, `video.wgsl`):**
  - Short clips (`preload=True`) load into a shared GPU `texture_2d_array`; long clips (`preload=False`) decode on demand.
  - `Sprite` sets `texture_filter="nearest"` for razor-sharp pixel art (`_2026/turbo_the_snail/turbo.py`).
  - **Critical closure fix (`turbo.py:117`):** Always close over `self.time_tracker.get_value()` inside updaters (`lambda _: sprite.set_time(self.time_tracker.get_value())`), NEVER `lambda t: sprite.set_time(t.get_value())` — `.animate` copies `time_tracker` and causes oscillation!
