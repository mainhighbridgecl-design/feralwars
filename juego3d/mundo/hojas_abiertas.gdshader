shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled, world_vertex_coords;
#include "res://juego3d/materiales/viento_miraluna.gdshaderinc"
uniform sampler2D grano : repeat_enable, filter_linear_mipmap;
uniform sampler2D ramillas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// 0 conserva Miraluna. Cada región comparte una variante del material.
uniform float region_hoja = 0.0;
varying vec3 local_p;
varying float cara_al_sol;
void vertex(){
	vec3 p=VERTEX-MODEL_MATRIX[3].xyz;
	local_p=p;
	cara_al_sol=NORMAL.y;
	vec3 delta=curva_mira(VERTEX,p.y,UV.x,max(0.,UV.y-1.),TIME,clima_mira);
	VERTEX+=delta;
	NORMAL.y-=dot(NORMAL.xz,delta.xz)*0.19;
	NORMAL=normalize(NORMAL);
}
void fragment(){
	vec2 plano=vec2(local_p.x+0.68*local_p.z,local_p.y+0.61*local_p.z-0.3*local_p.x);
	float gr=texture(grano,plano*0.79).r;
	float v=texture(grano,plano*1.73).r;
	vec3 tinta=COLOR.rgb;
	if(UV.y>0.48){
		if(UV2.x>7.5){
			float ala=abs(UV2.y-0.5);
			float veta_pino=0.5+0.5*cos(58.*(UV2.x-8.-ala*0.39));
			tinta*=0.74+0.23*gr+0.19*veta_pino+0.064*ala;
			BACKLIGHT=tinta*0.17;
		}else if(UV2.x>5.5){
			tinta+=vec3(0.16,0.081,0.006)*smoothstep(0.62,0.95,UV2.y);
			BACKLIGHT=tinta*0.13;
		}else if(UV2.x>3.5){
			// La nervadura sigue el pliegue de cada hoja, incluso al doblarse.
			float t=UV2.x-4.;
			float vena=abs(UV2.y-0.5)*2.;
			float principal=1.-smoothstep(0.006,0.066,vena);
			float secundarias=pow(max(0.,cos((t-vena*(0.183+0.04*t))*39.)),14.);
			tinta*=0.781+0.172*t+0.144*gr+0.085*abs(vena)+0.075*sin(9.*t+v*2.)+0.056*(UV2.y-0.5);
			tinta=mix(tinta,vec3(0.94,0.94,0.46),0.49*principal*(1.-t*0.58)+0.23*secundarias*(1.-vena*0.78));
			BACKLIGHT=tinta*(0.173+0.242*UV.x);
		}else if(UV2.x>1.5){
			// Gradiente de la garganta hacia el borde y nervios en abanico.
			float t=UV2.x-2.;
			float w=UV2.y-0.5;
			float surcos=pow(0.5+0.5*cos(29.*w/(t+0.24)+0.42*sin(9.*t)),6.);
			float fondo=smoothstep(0.045,0.686,t+0.24*abs(w)-0.082*surcos);
			float moteado=0.48*gr+0.52*v;
			float rubor=smoothstep(0.31,0.72,moteado);
			tinta=mix(tinta,vec3(1.,0.515,0.685),0.28-0.225*rubor);
			tinta=mix(vec3(0.73,0.109,0.263),tinta,fondo);
			tinta=mix(tinta,vec3(1.,0.899,0.859),smoothstep(0.55,1.04,t)*0.225);
			tinta*=0.862+0.079*gr+0.057*surcos;
			BACKLIGHT=tinta*0.275;
		}else{
			vec4 recorte=texture(ramillas,UV2,-0.46);
			if(recorte.a<0.33){discard;}
			tinta*=recorte.rgb*(0.93+0.15*gr);
			if(UV2.y>0.25 && UV2.y<0.5){tinta=mix(tinta,vec3(1.,0.68,0.76),0.18);}
			BACKLIGHT=tinta*(0.084+0.23*UV.x);
		}
	}else{
		float x=local_p.x+local_p.z*0.74+sin(local_p.y*3.0)*0.096;
		float veta=texture(grano,vec2(3.7*x+gr*0.2,local_p.y*0.37)).r;
		tinta*=0.71+0.19*gr+0.14*v+0.36*veta;
		float rugosa=texture(grano,vec2(10.4*x+veta,local_p.y*1.21)).r;
		float grieta=smoothstep(0.71,0.86,rugosa+0.32*gr)*(1.-smoothstep(0.59,0.91,veta));
		tinta*=1.08-0.30*grieta;
		tinta+=vec3(0.060,0.029,0.014)*smoothstep(0.59,0.86,veta+0.13*rugosa);
		float verdin=(1.-smoothstep(0.16,1.19,local_p.y))*smoothstep(0.41,0.76,veta+v*0.22);
		tinta=mix(tinta,vec3(0.29,0.38,0.149),verdin*0.76*(abs(region_hoja-1.)<.1 ? 0. : 1.));
	}
	if(region_hoja>0.5){
		if(region_hoja<1.5){
			// La nieve queda sobre las ramas, con claros entre las agujas.
			float arriba=smoothstep(0.18,0.83,cara_al_sol+0.73*(gr-0.44));
			float nieve=arriba*smoothstep(0.31,1.45,local_p.y);
			vec3 hielo=mix(vec3(.44,.69,.84),vec3(.99,.99,1.),0.31+gr*0.69);
			if(UV.y>0.48){
				tinta*=vec3(0.49,0.84,1.03);
				nieve*=.91;
			}else{
				float escarcha=(1.-smoothstep(.0,.73,local_p.y))*(.5+.38*v);
				tinta=mix(tinta*vec3(.88,.94,1.14),vec3(.55,.65,.76),escarcha);
			}
			tinta=mix(tinta,hielo*(0.81+0.25*v),nieve*0.97);
		}else if(UV.y>0.48){
			if(region_hoja<2.5){
				tinta=mix(vec3(.055,.035,.146),vec3(.79,.38,.83),clamp(0.86*tinta.g+0.3*gr,0.,1.));
			}else if(region_hoja<3.5){
				tinta*=vec3(0.59,0.91,0.94);
			}else if(region_hoja<4.5){
				tinta*=vec3(1.19,1.025,0.78);
			}else if(region_hoja<5.5){
				tinta*=vec3(0.72,0.90,1.13);
			}else{
				tinta=mix(vec3(.12,.046,.045),vec3(.78,.31,.083),clamp(tinta.g+0.19*gr,0.,1.));
			}
			BACKLIGHT=tinta*0.18;
		}
	}
	ALBEDO=tinta;
	ROUGHNESS=1.0;
}
