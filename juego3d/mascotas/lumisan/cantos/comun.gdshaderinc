// Lo que comparten todos los dibujos de un canto. Las distancias van en bloques; la zona mide exactamente `radio`.
// Los colores salen ya multiplicados por su cobertura (blend_premul_alpha): lo que se suma es luz y lo que tapa es pintura, así se lee igual sobre
// pasto al sol, arena o de noche.
uniform float radio = 4.0;
uniform float abre : hint_range(0.0, 1.0) = 1.0;            // hasta dónde se abrió la zona, de 0 a 1 del radio
uniform float fin : hint_range(0.0, 1.0) = 0.0;             // 1 = ya se fue
uniform float edad = 0.0;                                   // segundos de canto
uniform float dura = 6.0;
uniform float pulso_t = 9.0;                                // segundos desde el último pulso
uniform float nota : hint_range(0.0, 1.5) = 0.0;            // golpe de la última nota
uniform float angulo0 = 0.0;                                // desde dónde corre la melodía
uniform vec3 centro = vec3(0.0);                            // dónde está la zona en el mundo
uniform vec3 hondo : source_color = vec3(0.02, 0.26, 0.15);
uniform vec3 color : source_color = vec3(0.13, 0.85, 0.42);
uniform vec3 claro : source_color = vec3(0.80, 1.0, 0.78);
uniform sampler2D alturas : filter_linear, repeat_disable;  // el relieve de alrededor, en bloques sobre el ancla
uniform bool con_alturas = false;
uniform float alturas_lado = 9.0;

const float VUELTA = 6.28318530718;
const float PASO_PULSO = 1.18;                              // la onda de cada pulso llega al borde en 0.85 s

float relieve(vec2 xz) { return con_alturas ? textureLod(alturas, xz / alturas_lado + 0.5, 0.0).r : 0.0; }
float onda_pulso(float r, float ancho) { return exp(-pow((r - pulso_t * PASO_PULSO) / ancho, 2.0)) * (1.0 - smoothstep(0.70, 0.92, pulso_t)); }
float ruidito(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
