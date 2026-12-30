shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled, world_vertex_coords;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
void vertex(){
	if(UV.x>0.)VERTEX.xz+=hierba_mira(VERTEX,TIME)*.077*UV.x;
}
// UV2.x avanza de la base a la punta. UV2.y mide la distancia al nervio.
void fragment(){
	vec3 tono=COLOR.rgb;
	float luz=UV.y;
	if(luz>.29){
		float t=UV2.x;
		float y=abs(UV2.y);
		float detalle=1.-smoothstep(.056,.29,fwidth(t)+.32*fwidth(UV2.y));
		float medio=(1.-smoothstep(.012,.074,y))*smoothstep(.0,.19,t);
		float borde=smoothstep(.75,.99,y);
		if(luz>.49){
			float guias=cos((y+.076*sin(t*5.9)+t*.18)*17.);
			float surco=smoothstep(.71,1.,guias)*(1.-smoothstep(.22,.89,t));
			tono*=1.-.156*surco*detalle;
			tono+=vec3(.09,.056,.052)*(medio*.69+borde*.82)*detalle;
			if(luz>.9){
				vec2 motas=vec2(t*13.,UV2.y*4.25);
				motas.y+=.3*sin(motas.x*1.57);
				float mancha=(1.-smoothstep(.04,.207,length(fract(motas)-.5)))*smoothstep(.12,.44,t)*(1.-smoothstep(.41,.66,t));
				tono=mix(tono,vec3(.47,.086,.25),.54*mancha*detalle);
			}
			EMISSION=tono*.046*luz;
		}else{
			float vena=1.-smoothstep(.008,.076,abs(fract(5.1*t-1.34*y+.12*y*y)-.5));
			tono+=vec3(.148,.144,.049)*(medio*.74+vena*.32+borde*.32)*detalle;
		}
	}
	ALBEDO=tono;
	ROUGHNESS=1.;
	BACKLIGHT=tono*(.16*UV.x+.13*luz);
}
