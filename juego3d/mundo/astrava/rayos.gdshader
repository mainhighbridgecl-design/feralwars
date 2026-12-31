shader_type spatial;
render_mode world_vertex_coords,cull_disabled,unshaded,depth_draw_never,blend_add;
uniform sampler2D grano : filter_linear_mipmap,repeat_enable;
uniform vec3 direccion = vec3(-.48,.78,.26);
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
varying vec2 franja;
varying float luz;
void vertex(){
 vec3 centro=VERTEX-vec3(UV.x,0.,0.);
 vec3 eje=normalize(NORMAL);
 vec3 sol=normalize(direccion+vec3(.00001));
 float dia=smoothstep(.04,.53,sol.y);
 vec3 inclinacion=vec3(sol.x,0.,sol.z)*.52-eje*vec3(1.,0.,1.);
 vec3 ojo=CAMERA_POSITION_WORLD-centro;
 vec3 ancho_local=normalize(cross(eje+inclinacion,normalize(ojo))+vec3(.00001));
 VERTEX=centro+ancho_local*UV.x+inclinacion*(UV.y*12.9);
 franja=vec2(sign(UV.x),UV.y);
 luz=dia*(1.-clamp(clima_mira.y,0.,1.))*(1.-pow(abs(dot(normalize(ojo),normalize(eje+inclinacion))),4.));
}
void fragment(){
 float ruido=texture(grano,vec2(franja.x*.123+UV2.y*3.+TIME*.031,franja.y*.47+TIME*.022)).r;
 float caida=smoothstep(.0,.23,franja.y)*(1.-smoothstep(.47,.98,franja.y));
 float lateral=1.-smoothstep(.0,1.,abs(franja.x));
 ALBEDO=COLOR.rgb;
 ALPHA=.148*caida*lateral*luz*(.16+1.53*ruido);
}
