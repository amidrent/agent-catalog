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
    if (mob.opacity == 0.0) { discard; }
    clip_test(in.clip_distances);
    let p = in.xyz_coords.xy;
    let r = length(p);
    let src = mob.sources[0].xy;
    let d = length(p - src);
    let wave = 0.5 + 0.5 * cos(mob.wave_number * d - 4.0 * mob.time);
    let radial_fade = exp(-0.14 * r * r);
    return vec4f(mob.color * (0.25 + 0.75 * wave), mob.opacity * radial_fade);
}
