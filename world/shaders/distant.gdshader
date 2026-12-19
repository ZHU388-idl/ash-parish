shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
uniform sampler2D rock_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float texture_scale : hint_range(0.02, 0.3) = 0.10;
uniform float relief_depth : hint_range(0.0, 0.5) = 0.14;
uniform vec3 ridge_tint : source_color = vec3(0.70, 0.73, 0.72);
uniform vec3 haze_tint : source_color = vec3(0.43, 0.49, 0.51);

varying vec3 world_position;

void vertex() {
    world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
    // Distant ridges need broad geological variation, not noisy close-range rock detail.
    // World-scaled sampling and shallow normals avoid the shimmering speckle seen in the first review.
    vec2 uv = world_position.xz * 0.25 * texture_scale;
    vec3 sampled = texture(rock_tex, uv).rgb;
    vec3 rock = mix(vec3(0.33, 0.35, 0.35), sampled, 0.46) * ridge_tint;
    NORMAL_MAP = texture(rock_n, uv).rgb;
    NORMAL_MAP_DEPTH = relief_depth;
    float distance_to_camera = distance(CAMERA_POSITION_WORLD, world_position);
    float haze = smoothstep(105.0, 255.0, distance_to_camera);
    ALBEDO = mix(rock, haze_tint, haze * 0.78);
    ROUGHNESS = clamp(texture(rock_rough, uv).r, 0.88, 1.0);
    AO = 1.0;
}
