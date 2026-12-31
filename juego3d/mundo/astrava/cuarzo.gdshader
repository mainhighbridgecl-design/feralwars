shader_type spatial;
render_mode world_vertex_coords,cull_back,unshaded,depth_draw_never,blend_mix;
uniform sampler2D grano : filter_linear_mipmap,repeat_enable;
varying vec3 sitio;
varying vec3 cara;
void vertex(){
 sitio=VERTEX;
 cara=NORMAL;
}
void fragment(){
 vec3 V=normalize(CAMERA_POSITION_WORLD-sitio);
 vec3 N=normalize(cara);
 vec3 r=reflect(-V,N);
 float f=pow(1.-clamp(dot(N,V),.0,1.),3.);
 float h=UV.y;
 vec2 p=r.xz+sitio.xz*.009;
 float a=texture(grano,p*.79+UV2.y*.137).r;
 float faceta=clamp(.57+.24*r.x+.42*r.y+.21*r.z,.0,1.);
 float linea=abs(r.y*.54+r.x*.37+h*.22+.13*a-.36);
 float reflejo=(1.-smoothstep(.018,.098,linea))*.62+(1.-smoothstep(.0,.012,linea))*.35;
 float b=min(UV.x,1.-UV.x);
 float filo=1.-smoothstep(.0,.014,b);
 vec3 cielo=mix(vec3(.29,.38,.83),vec3(.82,1.,.99),faceta);
 vec3 brillo=mix(vec3(.25,.11,.6),cielo,faceta);
 brillo+=vec3(.54,.76,1.)*(reflejo+filo*.5+.48*f);
 ALBEDO=brillo;
 ALPHA=clamp(.047+.13*faceta+.21*f+.34*reflejo+.25*filo,.0,.71);
}
