shader_type spatial;
render_mode cull_disabled, diffuse_burley;
varying float value;
void vertex(){
    float t=TIME*1.28;
    VERTEX.x+=UV.y*UV.y*(.037*sin(t+VERTEX.z*.83+VERTEX.x*.51)+.009*sin(t*3.+VERTEX.x*3.1));
    value=UV.y;
}
void fragment(){
    ALBEDO=COLOR.rgb*(.07+.54*value);
    NORMAL=normalize((VIEW_MATRIX*vec4(.1,.94,.24,0.)).xyz);
    SPECULAR=.22;
    ROUGHNESS=.91;
    BACKLIGHT=COLOR.rgb*value*.26;
}
