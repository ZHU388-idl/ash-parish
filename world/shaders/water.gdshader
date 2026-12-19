shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
varying vec3 pos;
void vertex(){ pos=VERTEX; VERTEX.y += .023*sin(VERTEX.x*.74+VERTEX.z*.31+TIME*.72) + .012*cos(.54*VERTEX.z-TIME*.47); }
void fragment(){
    vec2 uv=pos.xz;
    vec2 a=texture(weather,uv*vec2(.066,.282)+TIME*vec2(.006,.036)).rg-.5;
    vec2 b=texture(weather,mat2(vec2(.73,.28),vec2(-.28,.73))*uv*vec2(.18,.82)+TIME*vec2(-.02,.033)).gr-.5;
    float d=distance(CAMERA_POSITION_WORLD,pos);
    vec2 rip=(a*.49+b*.27)*mix(1.,.4,smoothstep(16.,93.,d));
    NORMAL_MAP=vec3(.5+rip,1.);
    NORMAL_MAP_DEPTH=.77;
    ALBEDO=vec3(.018,.034,.033)*(.89+.23*texture(weather,uv*.047).r);
    METALLIC=.05;
    ROUGHNESS=.15+clamp(.5*a.x,-.03,.07);
    SPECULAR=.47;
}
