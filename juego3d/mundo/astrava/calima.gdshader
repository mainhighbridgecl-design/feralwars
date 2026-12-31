shader_type spatial;
render_mode world_vertex_coords,cull_disabled,unshaded,depth_draw_never,blend_mix,fog_disabled;
uniform sampler2D grano : filter_linear_mipmap,repeat_enable;
uniform sampler2D fondo : hint_screen_texture, repeat_disable, filter_linear;
varying vec2 esquina;
varying vec2 eje;
varying float peso;
void vertex(){
 vec3 centro=VERTEX-vec3(UV,0.);
 vec3 ojo=CAMERA_POSITION_WORLD-centro;
 vec3 lado=normalize(cross(vec3(.00001,1.,.00001),normalize(ojo)));
 vec3 arriba=normalize(cross(ojo,lado));
 VERTEX=centro+lado*UV.x+arriba*UV.y;
 esquina=sign(UV);
 eje=centro.xz*.137;
 peso=smoothstep(.63,2.8,length(ojo))*(1.-smoothstep(21.,52.,length(ojo)));
}
void fragment(){
 vec2 uv=eje+esquina*vec2(.34,.23)-vec2(.036,.34)*TIME;
 float a=texture(grano,uv).r;
 float b=texture(grano,uv*vec2(1.78,1.14)+vec2(.41,.0)*a).r;
 float k=peso*(1.-smoothstep(.12,.96,dot(esquina,esquina)));
 vec2 cambio=vec2((a-.5)*.0054,(b-.5)*.0092);
 ALBEDO=texture(fondo,clamp(SCREEN_UV+cambio*k,vec2(.002),vec2(.998))).rgb;
 ALPHA=.79*k;
}
