shader_type spatial;
render_mode unshaded, cull_disabled;
varying float pulse;
void vertex() {
    float t = UV.y;
    float sway = sin(TIME*8.37+UV.x) + 0.40*sin(TIME*17.2+UV.x*2.1);
    VERTEX.x += t*t*(0.004*sway - 0.002);
    VERTEX.z += t*t*0.0026*sin(TIME*11.3+UV.x*.71);
    VERTEX.y += t*0.0038*sway;
    pulse = 1.0+0.091*sway;
}
void fragment() {
    float t=UV.y;
    vec3 hot = mix(vec3(.98,.26,.056),vec3(1.0,.63,.212),smoothstep(.0,.35,t));
    ALBEDO = hot*pulse*(1.25+3.1*sin(3.14159*t));
}
