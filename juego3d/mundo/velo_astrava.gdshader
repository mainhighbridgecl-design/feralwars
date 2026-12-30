shader_type spatial;
render_mode unshaded, cull_disabled;
uniform vec3 tinta : source_color;
uniform sampler2D grano : repeat_enable,filter_linear_mipmap;
uniform int forma; // dintel, bóveda, óculo o arco apuntado
uniform float flujo;
void fragment() {
	vec2 q = vec2(2.*UV.x-1.,1.-UV.y);
	float x = abs(q.x);
	float f = min(1.-q.y,1.-x);
	if (forma==0) { f=min(f,1.-x-.16*q.y); }
	if (forma==1) { f=1.-length(vec2(q.x,max(0.,(q.y-.53)/.47))); }
	if (forma==2) { f=1.-length(vec2(q.x,(q.y-.5)*2.)); }
	if (forma==3) { f=min(1.-x,1.-q.y-.31*pow(x,1.55)); }
	if (f<.0) { discard; }
	float tiempo = TIME*.19*flujo;
	vec2 v = vec2(q.x,(q.y-.5)*2.);
	float r = length(v);
	float a = tiempo+1.8*r;
	vec2 gira = mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*v;
	vec2 onda = forma==2 ? gira*.72 : (q*vec2(.51,.73)-vec2(.0,tiempo));
	float nube = texture(grano,onda*.49).r;
	float hebra = texture(grano,onda*vec2(1.43,.72)+.29*nube).r;
	float aurora = smoothstep(.40,.81,nube*.5+hebra*.5);
	float filo = (1.-smoothstep(.002,.046,f))+.36*exp(-9.*f);
	float velo = (.22+.78*aurora)*(.22+.78*smoothstep(.28,1.15,r));
	float luz = .76+.16*sin(2.2*TIME+q.y*5.+nube);
	vec3 c = mix(vec3(.012,.018,.044),tinta,.075+velo*luz);
	c += (tinta+.24)*filo;
	if (forma!=2) { c += tinta*exp(-12.*q.y)*.86; }
	ALBEDO = c;
}
