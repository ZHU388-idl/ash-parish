shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_never;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
varying vec3 wp;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
    vec2 uv=vec2(wp.x+wp.z,-wp.y);
    float dirt=texture(weather,uv*vec2(1.7,.33)).g*.51+texture(weather,uv*.38).r*.34+texture(weather,uv*3.75).g*.15;
    float crust=smoothstep(.49,.68,dirt);
    ALBEDO=mix(vec3(.063,.104,.112),vec3(.32,.28,.18),crust*.45);
    ROUGHNESS=.109+.37*crust;
    SPECULAR=.68;
    ALPHA=.19+crust*.35+.41*pow(1.-clamp(abs(dot(NORMAL,VIEW)),0.,1.),3.);
}
