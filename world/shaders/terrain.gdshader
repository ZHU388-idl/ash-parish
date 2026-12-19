shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

uniform sampler2D survey_map : filter_linear, repeat_disable;
uniform sampler2D grass_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D earth_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D earth_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mud_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mud_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D track_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D track_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dust_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dust_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D burn_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
uniform float texture_scale = 0.372;

varying vec3 world_pos;
varying float baked_ao;

void vertex() {
    vec4 wp = MODEL_MATRIX * vec4(VERTEX, 1.0);
    world_pos = wp.xyz;
    baked_ao = COLOR.a;
}

void fragment() {
    // Survey-mask channels are authored from the continuous road/ground model:
    // R=road, G=bare soil, B=puddle, A=field. Sampling in world space avoids UV seams.
    vec2 map_uv = vec2((world_pos.x + 94.0) / 192.0, (62.0 - world_pos.z) / 192.0);
    vec4 m = texture(survey_map, map_uv);
    vec2 p = world_pos.xz;
    vec3 broad=texture(weather,p*.067).rgb;
    vec3 wear=texture(weather,p*.271+vec2(.021,.36)).rgb;
    vec3 mottled=texture(weather,p*.83).rgb;
    float grain=(broad.r-.5)*.48+(wear.r-.5)*.28+(mottled.g-.5)*.22;
    float road = smoothstep(.12,.78,m.r+grain);
    float bare = smoothstep(.20,.78,m.g-grain);
    float pool = smoothstep(.53,.97,m.b+grain*.76-.24*abs(mottled.b-.52))*road;
    float wet = clamp(.18+.8*m.b+grain*1.4+smoothstep(.22,1.57,-world_pos.y),0.,1.);
    vec2 uv=p*texture_scale;
    vec2 st=uv*mat2(vec2(.78,-.28),vec2(.28,.78));
    float asphalt_mix=smoothstep(.32,.82,broad.r*.66+wear.g*.34+.17*grain);
    vec3 lane=mix(texture(track_tex,uv*.67).rgb,texture(asphalt_tex,uv*.93).rgb,asphalt_mix*.86);
    vec3 dirt=mix(texture(earth_tex,st).rgb*.68,texture(mud_tex,uv*.61).rgb*.77,bare);
    vec3 c=mix(dirt,texture(grass_tex,st*1.3).rgb*vec3(.92,.83,.62),.7*m.a);
    c=mix(c,lane,road*.84);
    float charred=smoothstep(.57,.8,broad.g*.7+wear.r*.3);
    c=mix(c,texture(burn_tex,st*.55).rgb*.59,.5*charred);
    c=mix(c,texture(dust_tex,uv*.64).rgb*.45,smoothstep(.12,.28,grain)*.43);
    c*=mix(vec3(.75,.73,.69),vec3(1.28,1.2,1.04),broad.r)*(.82+wear.g*.4);
    ALBEDO=mix(c*(1.-wet*.57),vec3(.017,.026,.026),pool*.73);
    vec3 n1=mix(texture(track_n,uv*.67).rgb,texture(asphalt_n,uv*.93).rgb,asphalt_mix*.74);
    vec3 n2=mix(texture(earth_n,st).rgb,texture(mud_n,uv*.61).rgb,bare);
    vec3 n=mix(mix(n2,texture(grass_n,st*1.3).rgb,m.a*.6),n1,road*.83);
    NORMAL_MAP=mix(n,vec3(.5+(wear.gb-.5)*.09,1.),pool);
    NORMAL_MAP_DEPTH=.91;
    ROUGHNESS=mix(.94-.27*wet,.272+.12*wear.r,pool);
    METALLIC=0.;
    SPECULAR=mix(.32,.135,pool);
    AO=clamp(baked_ao,.12,1.);
    AO_LIGHT_AFFECT=.38;
}
