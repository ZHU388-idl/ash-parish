shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D metal_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
uniform sampler2D render_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D render_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float normal_depth = .7;
uniform float metallic_scale = .55;
uniform float flaking = 0.0;
uniform float iron = 0.0;
uniform bool coach = false;
uniform bool bole = false;
uniform bool dry_wood = false;
varying vec3 wp;
varying vec3 wn;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=MODEL_NORMAL_MATRIX*NORMAL;}
void fragment(){
    vec2 w=vec2(dot(wp.xz,vec2(.819,-.66)), -wp.y + .26*dot(wp.xz,vec2(.5,.62))*abs(wn.y));
    vec3 large=texture(weather,w*vec2(.125,.125)).rgb;
    vec3 m=texture(weather,w*vec2(.407,.36)+vec2(.16,.54)).rgb;
    vec3 small=texture(weather,w*1.16).rgb;
    vec3 c=texture(albedo_tex,UV).rgb;
    vec3 n=texture(normal_tex,UV).rgb;
    // A continuous metre-scale bark projection crosses the root swell and the Y-shaped collars.
    // Branch shadows and water-darkened ridges come from the fused surface, not polygon seams.
    if (bole) {
        vec3 axis=normalize(wn);
        vec3 weights=pow(abs(axis),vec3(3.5));
        weights/=max(0.0001,weights.x+weights.y+weights.z);
        vec3 w0=wp*vec3(.91,.81,.91)+.012*(large.rgb-.5)+.0013*(m.rgb-.5);
        vec2 a=w0.zy, b=w0.xz, d=w0.xy;
        c=texture(albedo_tex,a).rgb*weights.x+texture(albedo_tex,b).rgb*weights.y+texture(albedo_tex,d).rgb*weights.z;
        vec2 na=texture(normal_tex,a).xy*2.-1.;
        vec2 nb=texture(normal_tex,b).xy*2.-1.;
        vec2 nd=texture(normal_tex,d).xy*2.-1.;
        vec3 bump=vec3(0.,na.y,na.x)*weights.x+vec3(nb.x,0.,nb.y)*weights.y+vec3(nd.x,nd.y,0.)*weights.z;
        NORMAL=normalize((VIEW_MATRIX*vec4(axis+.81*bump,0.)).xyz);
        c*=mix(vec3(.57,.58,.45),vec3(.99,.999,.994),smoothstep(.24,.7,m.r+.11*wp.y+.09*axis.y));
        c*=mix(.71,1.19,smoothstep(.17,.69,small.g*.36+large.b*.21+m.g*.43));
        float flecks=small.g*.26+m.r*.24+large.r*.23+texture(weather,w*2.65).g*.17+.10*axis.y;
        c=mix(c,vec3(.225,.24,.163)*(.57+.47*small.r),smoothstep(.59,.625,flecks)*.61);
        n=vec3(.5,.5,1.);
    }
    float vertical=1.-smoothstep(.45,.81,abs(wn.y));
    // Long change of colour from water paths, distinct from the dry mortar chips.
    vec2 rivulets=vec2(w.x*.36+.021*(m.r-.5),w.y*.12);
    vec3 streak=texture(weather,rivulets).rgb;
    float runoff=smoothstep(.51,.735,large.b*.37+streak.b*.38+m.b*.16+small.g*.09);
    float drip=smoothstep(.51,.723,streak.b*.69+m.b*.31)*vertical;
    float damp=(1.-smoothstep(.30,2.15,wp.y+(large.r-.5)*2.+(m.r-.5)*.6))*vertical;
    float paint=0.;
    if(flaking>.01){
        vec2 plaster_uv=w*.39;
        vec3 plaster=texture(render_color,plaster_uv).rgb;
        float mask=large.r*.58+m.r*.27+small.g*.13+.17*(plaster.g-.21)+.13*runoff+flaking-.12*damp;
        paint=smoothstep(.697,.728,mask)*vertical;
        float edge=smoothstep(.649,.692,mask)*(1.-paint)*vertical;
        c=mix(c,plaster*vec3(.84,.78,.64),paint)*(1.-.38*edge);
        n=mix(n,texture(render_n,plaster_uv).rgb,paint);
    }
    c=mix(c,c*vec3(.56,.32,.17),iron*smoothstep(.42,.78,m.r));
    c*=mix(vec3(1.),vec3(.49,.52,.38),damp*(.66+m.g*.31));
    c*=clamp(.61+large.r*.46+m.r*.28+small.g*.09,.58,1.38)*(1.-.45*runoff*vertical);
    if(flaking>.01){
        c*=mix(vec3(1.),vec3(.44,.46,.35),clamp(drip*.7+damp*.34,0.,1.));
        c*=mix(vec3(.73,.765,.73),vec3(1.03,1.02,.97),smoothstep(.26,.67,large.r));
    }
    c*=mix(vec3(1.),vec3(.43,.265,.13),drip*iron*.62);
    if (coach) {
        // Oxidation shows through flecks of desaturated factory enamel and long vertical streaks.
        vec3 chips=texture(weather,w*vec2(2.6,1.8)).rgb;
        float wear=smoothstep(.49,.62,.36*chips.g+.31*large.r+.24*m.g+.09*runoff);
        vec3 enamel=vec3(.082,.098,.080)*(.53+.62*large.g+.28*chips.r);
        c=mix(enamel,c*vec3(.83,.48,.26),wear);
    }
    ALBEDO=c*COLOR.rgb*mix(.64,1.,COLOR.a);
    NORMAL_MAP=n;
    NORMAL_MAP_DEPTH=normal_depth;
    ROUGHNESS=clamp(mix(texture(roughness_tex,UV).r,.94,paint)-.14*damp-.08*runoff,.34,1.);
    METALLIC=texture(metal_tex,UV).r*metallic_scale;
    AO=clamp(COLOR.a*texture(ao_tex,UV).r,.1,1.);
    AO_LIGHT_AFFECT=.23;
    if (dry_wood) { ROUGHNESS=max(.86,ROUGHNESS); SPECULAR=.135; METALLIC=0.; }
    if (bole) { ROUGHNESS=.91; SPECULAR=.19; METALLIC=0.; }
}
