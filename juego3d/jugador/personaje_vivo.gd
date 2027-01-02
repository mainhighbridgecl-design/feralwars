extends Node3D
## Personaje jugable con esqueleto (Maine Coon, Esfinge, Mau egipcio, gato negro, Bobtail japonés, Siamés, Angora, Mastín tibetano, Golden Retriever, Labrador, Husky siberiano, Beagle y Rottweiler; las demás razas siguen con sus cuadros de vóxeles). Se viste por partes con lo que lleva puesto, y elige
## solo qué animación va según lo que está pasando: corre, salta, pega mientras corre, lanza una habilidad, le duele, se marea, cae... y siente:
## se asusta si le pegan de improviso, posa después de ganar, se enoja si lo dejaron mal, y cuando nadie lo apura se lame, se peina o juega con el ovillo.
##
## Cómo entra al juego sin cambiarle nada al resto: razas.gd devuelve cinco nodos vacíos (los «cuadros» de siempre) y este va al lado. Quien lo maneja
## (jugador3d.gd, jugador_remoto.gd) tiene contar_a(vivo), que en cada cuadro le dice cómo está. En los visores (retrato, selección de personaje, portada)
## no hay quién le cuente: mira cuál de los cinco cuadros dejaron a la vista y hace lo que corresponde.
##
## El modelo y sus animaciones los escribe herramientas/maine_coon_juego.py: cada cosa que se pone es una malla (armadura_0, casco_0...; 0 de cerca, 2 de
## lejos) sobre un mismo esqueleto. Las animaciones que terminan en _x2 están guardadas al doble de largo (Godot importa a 30 cuadros).

const Son := preload("res://juego3d/audio/son.gd")
const Estela := preload("res://juego3d/jugador/estela_arma.gd")
const Estados := preload("res://juego3d/habilidades/estados.gd")
const Hechizos := preload("res://juego3d/habilidades/recetas_esfinge.gd")
const Tajos := preload("res://juego3d/habilidades/recetas_negro.gd")
const Punos := preload("res://juego3d/habilidades/recetas_negro_monje.gd")
const Katana := preload("res://juego3d/habilidades/recetas_bobtail.gd")
const PunosSiames := preload("res://juego3d/habilidades/recetas_siames.gd")
const Milagros := preload("res://juego3d/habilidades/recetas_angora_clerigo.gd")
const Maleficios := preload("res://juego3d/habilidades/recetas_labrador_brujo.gd")
const Yunta := preload("res://juego3d/habilidades/recetas_yunta.gd")
const Cacerias := preload("res://juego3d/habilidades/recetas_beagle_rastreador.gd")
const Clases := preload("res://juego3d/progresion/clases.gd")

const CARPETA := "res://arte3d/vivos/%s/"
const RAZAS := ["gato_maine_coon", "gato_esfinge", "gato_mau_egipcio", "gato_gato_negro", "gato_gato_rubio", "gato_siames", "gato_angora", "perro_mastin_tibetano", "perro_golden_retriever", "perro_labrador", "perro_husky_siberiano", "perro_beagle", "perro_rottweiler"]
const CON_HEMBRA := ["gato_maine_coon", "gato_esfinge", "gato_mau_egipcio", "gato_gato_negro", "gato_gato_rubio", "gato_siames", "gato_angora", "perro_golden_retriever", "perro_labrador", "perro_beagle"]     # de estas también está la hembra, con su propio cuerpo: carpeta <raza>_hembra y sus gestos en PROPIO
const RANURAS := ["casco", "armadura", "pantalones", "zapatos", "arma"]
const RAREZA := {"normal": 0, "superior": 1, "epico": 2, "legendario": 3}
## Lo que cada jugador elige al crear su personaje (o después, en la peluquería), en este orden: color del pelaje, color de las rayas, modelo de las rayas, color de
## ojos, pecho y patas, nariz y almohadillas, marcas (cicatriz y oreja mordida), melena y mirada (el modelo de los ojos: herramientas/ojos_al_juego.py). Viaja como una lista de números, cara["tonos"], y cada número es el lugar en
## las listas de datos.json (las escribe herramientas/maine_coon_tonos.py). 0 = el de siempre. Los rasgos nuevos van al final: el servidor guarda la lista tal cual.
const RASGOS := ["pelaje", "raya", "dibujo", "ojo", "claro", "nariz", "marca", "melena", "mirada"]
## De esos, los que cambian la forma: cada opción trae sus mallas ("v" en datos.json). Los demás solo cambian el color.
const DE_FORMA := ["marca", "melena", "mirada"]
## Con cuánto de la altura de la pantalla (0..1) se dibuja la malla entera y la media, según la calidad (0..3).
const PIEL_ENTERA := [0.20, 0.24, 0.42, 9.0]
const PIEL_MEDIA := [0.065, 0.075, 0.10, 0.12]
const ALTO := 1.88                   # bloques, con las orejas, tal como está modelado (por porte: como se ve)
const SOBRE_SILLA := 0.41            # del asiento (donde van los pies de los de vóxeles) a la silla, menos lo que le cuelga la cola: ahí se sienta

enum { NADA, GESTO, DOLOR, GOLPE, CONTROL, CAIDO }        # lo de más peso no lo corta lo de menos

## Lo que hace cada habilidad: el clip y desde qué segundo la hoja deja estela.
const HABILIDADES := {
	"tajo_giratorio": "Tajo_giratorio", "embestida": "Embestida", "estocada_del_leon": "Estocada", "golpe_partidor": "Partidor",
	"corte_del_rey": "Corte_del_rey", "grito_de_guerra": "Grito", "muro_de_acero": "Muro", "golpe_de_pomo": "Pomo",
	"segundo_aliento": "Aliento", "fortaleza": "Fortaleza", "rugido": "Rugido", "salto_aplastante": "Aplastante",
	"tajo_doble": "Tajo_doble", "torbellino_de_acero": "Torbellino", "furia_del_bosque": "Furia",
}
## Sus otras dos clases (juego/datos/clases.json): las piezas las hace herramientas/maine_coon_clases.py y van en clases.glb, sobre los mismos huesos.
## cambia: qué malla lleva en vez de la suya en cada ranura · suma: la que se agrega a la suya ·
## adornos: los de épico o legendario que igual le van (las alas) · armado: si pelea con las animaciones de la espada ·
## traje: con qué colores lo pinta personaje.gdshader (ella, dos más) · habilidades: qué gesto hace con cada una: [animación, velocidad], o una racha:
## [las que se alternan, cada cuántos segundos, cuántas].
const CLASES := {
	"samurai": {"cambia": {"arma": "arma_samurai"}, "suma": {"casco": "casco_samurai"}, "armado": true, "traje": 1, "habilidades": {
		"tajo_del_cerezo": ["Corte_del_rey", 1.15], "corte_en_cruz": ["Tajo_doble", 1.0], "corte_ascendente": ["Ataque2", 1.1], "hoja_de_luna": ["Partidor", 1.0],
		"tormenta_de_cerezos": ["Torbellino", 0.66], "guardia_de_acero": ["Muro", 0.8], "kiai": ["Grito", 1.0], "contragolpe": ["Pomo", 1.0], "postura_de_la_grulla": ["Fortaleza", 1.0],
		"voluntad_inquebrantable": ["Rugido", 1.0], "paso_fugaz": ["Embestida", 1.3], "onda_de_filo": ["Ataque3", 1.1], "filo_de_viento": ["Ataque1", 1.1],
		"mil_filos": ["Tajo_doble", 0.8], "duelo_de_honor": ["Grito", 1.0]}},
	"monje": {"cambia": {"arma": "arma_monje", "armadura": "armadura_monje"}, "suma": {}, "adornos": ["armadura_legendario"], "armado": false, "traje": 2, "habilidades": {
		"rafaga_de_punos": [["Zarpazo1", "Zarpazo2"], 0.22, 5], "cien_golpes": [["Zarpazo1", "Zarpazo2"], 0.22, 8], "mil_palmas": [["Zarpazo2", "Zarpazo1"], 0.25, 6],
		"patada_voladora": ["Aplastante", 1.0], "codazo": ["Pomo", 1.0], "palma_interior": ["Estocada", 0.9], "puno_del_dragon": ["Estocada", 0.8], "palmada_de_aire": ["Estocada", 1.0],
		"torbellino": ["Torbellino", 1.0], "remolino": ["Torbellino", 1.2], "tornado": ["Tajo_giratorio", 0.9], "paso_del_viento": ["Embestida", 1.3],
		"meditacion": ["Aliento", 0.68], "toque_vital": ["Aliento", 1.4], "explosion_de_chi": ["Fortaleza", 1.1]}},
}
const ESTELAS := {
	"Ataque1": [[0.21, 0.43]], "Ataque2": [[0.19, 0.44]], "Ataque3": [[0.19, 0.40]], "Tajo_giratorio": [[0.17, 0.58]], "Torbellino": [[0.18, 1.72]],
	"Estocada": [[0.13, 0.25]], "Partidor": [[0.12, 0.25]], "Corte_del_rey": [[0.14, 0.40]], "Tajo_doble": [[0.11, 0.29], [0.33, 0.51]], "Aplastante": [[0.38, 0.53]],
}
const CON_EFECTOS := ["Aterriza", "Ataque3", "Partidor", "Aplastante", "Muro", "Fortaleza", "Aturdido", "Cae", "Caido", "Victoria", "Risa", "Enojo", "Tristeza",
	"Sorpresa", "Carino", "Orgullo", "Baile", "Ovillo", "Se_peina", "Dormido"]
## Los que muestran una emoción: ahí la cara elegida al crear el personaje casi no se suma.
const CON_CARA := ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Ovillo", "Se_lame", "Se_estira", "Dormido", "Se_duerme",
	"Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Aliento", "Grito", "Rugido", "Furia", "Herido"]
## Mientras hace esto, el mandoble está clavado en el suelo y no en la mano.
const CLAVADO := ["Baile", "Carino", "Ovillo", "Se_estira", "Se_sienta", "Sentado", "Se_duerme", "Dormido", "Despierta", "Se_para", "Planta", "Recoge"]
const PIERNAS := ["Maine_Coon", "Cadera", "MusloD", "MusloI", "CanillaD", "CanillaI", "RodilleraD", "RodilleraI", "PieD", "PieI", "GarraD", "GarraI",
	"Faldon0", "Faldon1", "Faldon2", "Faldon3", "Faldon4", "Faldon5", "Tabardo", "Ovillo", "Bolsa", "Sardina",
	"Cola0", "Cola1", "Cola2", "Cola3", "Cola4", "Cola5", "Cola6", "Cola7", "Cola8"]
const V_CAMINA := 1.0                # bloques por segundo a los que el paso calza con el suelo
const V_CORRE := 3.0
const SUELTA := 0.2                  # lo que tarda en salir una habilidad desde que se lanza (golpe_arma.gd, PREPARA)
const RACHA_DESDE := 0.06            # de cada zarpazo de una racha se ve solo esto: desde que arranca hasta que pegó
const RACHA_HASTA := 0.30
## Lo que suena con cada animación: [nombre, en qué segundo, cada cuánto (1 = siempre)]. Los hace herramientas/maine_coon_sonidos.py, ya bajitos: los oye todo el rato.
const SUENA := {
	"Risa": [["mc_risa", 0.22]], "Enojo": [["mc_grunido", 0.10], ["mc_pisoton", 0.49], ["mc_pisoton", 0.93], ["mc_enojo", 1.22]],
	"Tristeza": [["mc_triste", 0.95]], "Sorpresa": [["mc_susto", 0.03]], "Carino": [["mc_ronroneo", 0.45]], "Saludo": [["mc_hola", 0.25]],
	"Orgullo": [["mc_mhm", 1.30], ["mc_destello", 1.60]], "Se_lame": [["mc_lame", 0.56]], "Ovillo": [["mc_ovillo", 0.80], ["mc_silba", 3.90]],
	"Se_peina": [["mc_peina", 0.45]], "Se_estira": [["mc_bostezo", 0.55]], "Se_duerme": [["mc_bostezo", 0.05, 0.5]], "Victoria": [["mc_victoria", 0.30]], "Baile": [["mc_baile", 0.0]],
	"Rugido": [["mc_rugido", 0.10]], "Grito": [["mc_grito", 0.08]], "Furia": [["mc_furia", 0.05]], "Aliento": [["mc_aliento", 0.12]], "Fortaleza": [["mc_pecho", 0.13]],
	"Ataque1": [["mc_esfuerzo1", 0.21, 0.25]], "Ataque2": [["mc_esfuerzo1", 0.21, 0.25]], "Ataque3": [["mc_esfuerzo2", 0.20, 0.65]], "Zarpazo1": [["mc_esfuerzo1", 0.08, 0.35]],
	"Partidor": [["mc_esfuerzo2", 0.08]], "Aplastante": [["mc_esfuerzo2", 0.36]], "Corte_del_rey": [["mc_esfuerzo2", 0.12]], "Estocada": [["mc_esfuerzo1", 0.14]], "Embestida": [["mc_esfuerzo2", 0.05]],
	"Tajo_doble": [["mc_esfuerzo1", 0.12], ["mc_esfuerzo1", 0.33]], "Tajo_giratorio": [["mc_esfuerzo1", 0.16]], "Pomo": [["mc_esfuerzo1", 0.14]], "Despierta": [["mc_susto", 0.02]], "Levanta": [["mc_levanta", 0.10]],
}

## Los quince hechizos del Esfinge, él y ella (cada uno con su propia animación), y cuándo se suelta cada uno.
const HECHIZOS := {
	"bola_de_fuego": "Bola_de_fuego", "muro_de_llamas": "Muro_de_llamas", "dardo_de_fuego": "Dardo_de_fuego", "columna_de_fuego": "Columna_de_fuego", "meteoro": "Meteoro",
	"lanza_de_hielo": "Lanza_de_hielo", "nova_helada": "Nova_helada", "fragmentos_de_hielo": "Fragmentos_de_hielo", "prision_de_hielo": "Prision_de_hielo", "ventisca": "Ventisca",
	"chispa": "Chispa", "teletransporte": "Teletransporte", "descarga": "Descarga", "campo_estatico": "Campo_estatico", "tormenta_electrica": "Tormenta_electrica",
}
const SALE_HECHIZO := {                # el muro sale apenas se lanza, sin esperar SUELTA: por eso lleva 0,2 de más
	"Ataque1": 0.32, "Ataque2": 0.32, "Ataque3": 0.32, "Dardo_de_fuego": 0.20, "Nova_helada": 0.20, "Fragmentos_de_hielo": 0.20, "Chispa": 0.20, "Teletransporte": 0.20,
	"Bola_de_fuego": 0.60, "Muro_de_llamas": 0.80, "Lanza_de_hielo": 0.60, "Descarga": 0.60, "Columna_de_fuego": 1.0, "Prision_de_hielo": 1.0, "Campo_estatico": 1.0,
	"Meteoro": 1.5, "Ventisca": 1.5, "Tormenta_electrica": 1.5,
}
const PIERNAS_ESFINGE := ["Esfinge", "Cadera", "MusloD", "MusloI", "CanillaD", "CanillaI", "PieD", "PieI", "GarraD", "GarraI", "MedioIngleD", "MedioIngleI", "MedioRodillaD", "MedioRodillaI",
	"MedioTobilloD", "MedioTobilloI", "Cola0", "Cola1", "Cola2", "Cola3", "Cola4", "Cola5", "Cola6", "Cola7", "Cola8", "Pincel", "PincelE",
	"Falda2_0", "Falda2_2", "Falda2_4", "Falda2_6", "Falda2_8", "Falda2_10", "Falda2_12", "Falda2_14", "Falda2_16",
	"Falda5_0", "Falda5_2", "Falda5_4", "Falda5_6", "Falda5_8", "Falda5_10", "Falda5_12", "Falda5_14", "Falda5_16",
	"Falda8_0", "Falda8_2", "Falda8_4", "Falda8_6", "Falda8_8", "Falda8_10", "Falda8_12", "Falda8_14", "Falda8_16", "Grimorio", "Estuche", "Frasco0", "Frasco1", "Frasco2"]

## El Mau egipcio, él y ella (herramientas/mau_juego.py). Pelea de lejos: el arco va en la mano D y la I tira la cuerda, así que no deja estela, y sus flechas y efectos
## están en juego3d/habilidades/recetas_mau.gd. Lo que suena y qué gestos llevan piezas sueltas viene en su datos.json («suena», «con_efectos»).
## tira: su arma dispara (punta_arma es la flecha puesta en la cuerda, y puede quedarse tensando).
const MAU_HABILIDADES := {
	"disparo_cargado": "Disparo_cargado", "flecha_perforante": "Flecha_perforante", "tiro_rapido": "Tiro_rapido", "flecha_explosiva": "Flecha_explosiva",
	"ojo_del_halcon": "Ojo_del_halcon", "flecha_multiple": "Flecha_multiple", "salto_atras": "Salto_atras", "disparo_de_retirada": "Disparo_de_retirada",
	"tormenta_de_flechas": "Tormenta_de_flechas", "lluvia_de_flechas": "Lluvia_de_flechas", "flecha_de_enredadera": "Flecha_de_enredadera",
	"trampa_de_espinas": "Trampa_de_espinas", "flecha_de_savia": "Flecha_de_savia", "enjambre_de_escarabajos": "Enjambre", "halcon_companero": "Halcon_companero",
}
const MAU_CLAVADO := ["Cae", "Caido", "Levanta", "Carino", "Baile", "Planta", "Recoge", "Se_estira", "Se_sienta", "Sentado", "Se_para", "Se_duerme", "Dormido", "Despierta"]
const MAU_CON_CARA := ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_lame", "Afina", "Se_estira", "Dormido", "Se_duerme",
	"Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Disparo_cargado", "Cargado", "Ojo_del_halcon", "Trampa_de_espinas", "Halcon_companero", "Herido"]
const MAU_TENSO := 1.42                  # Disparo cargado: hasta aquí tira de la cuerda, y de aquí en adelante la aguanta («Cargado»)

## El gato negro, él y ella (herramientas/negro_juego.py). Lleva una daga en cada mano (los huesos DagaD y DagaI; la I, con la hoja para atrás). Sus tajos y sus efectos están en
## juego3d/habilidades/recetas_negro.gd, así que no deja estela. Lo que suena y qué gestos llevan piezas sueltas viene en su datos.json.
## tajos: cada ataque básico dibuja los suyos · se_borra: al hacerse invisible quedan el borde y los ojos, en vez de esconder el modelo entero.
const NEGRO_HABILIDADES := {
	"doble_punalada": "Doble_punalada", "abanico_de_dagas": "Abanico_de_dagas", "corte_bajo": "Corte_bajo", "tormenta_de_acero": "Tormenta_de_acero",
	"danza_de_cuchillas": "Danza_de_cuchillas", "paso_sombrio": "Paso_sombrio", "invisible": "Invisible", "garra_sombria": "Garra_sombria", "emboscada": "Emboscada",
	"mil_sombras": "Mil_sombras", "dagas_envenenadas": "Dagas_envenenadas", "bomba_de_humo": "Bomba_de_humo", "saco_de_pimienta": "Saco_de_pimienta",
	"cascabel_trampa": "Cascabel_trampa", "golpe_de_suerte": "Golpe_de_suerte",
}
const NEGRO_CADENAS := [["HombroD", "BrazoD", "AntebrazoD", "ManoD", "DagaD"], ["HombroI", "BrazoI", "AntebrazoI", "ManoI", "DagaI"]]
const NEGRO_CLAVADO := ["Cae", "Caido", "Levanta", "Victoria", "Carino", "Baile", "Planta", "Recoge", "Se_lame", "Moneda", "Se_estira", "Se_sienta", "Sentado", "Se_para", "Se_duerme",
	"Dormido", "Despierta", "Monta", "Monta_corre"]      # aquí las tiene en las vainas, en el suelo o en el aire
const NEGRO_CON_CARA := ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_lame", "Moneda", "Se_estira", "Dormido", "Se_duerme",
	"Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Invisible", "Dagas_envenenadas", "Saco_de_pimienta", "Cascabel_trampa", "Golpe_de_suerte", "Herido"]

## El gato negro de Monje (herramientas/monje_juego.py). Su ropa, sus puños y sus animaciones vienen en monje.glb, y en monje.json lo que en el Asesino está en datos.json: colores de cada
## rareza, sonidos, qué gestos llevan piezas sueltas y cuáles de los de siempre hace a su manera («otras»). Sus efectos están en juego3d/habilidades/recetas_negro_monje.gd.
## punos: su arma son las manos, no hay hoja ni punta · siempre: los gestos de siempre los hace a su manera también sin los puños puestos.
const NEGRO_MONJE := {
	"clavado": [], "punos": true, "siempre": true, "del_arma": "",
	"habilidades": {
		"rafaga_de_punos": "Rafaga_de_punos", "patada_voladora": "Patada_voladora", "codazo": "Codazo", "cien_golpes": "Cien_golpes", "puno_del_dragon": "Puno_del_dragon",
		"torbellino": "Torbellino", "paso_del_viento": "Paso_del_viento", "palmada_de_aire": "Palmada_de_aire", "remolino": "Remolino", "tornado": "Tornado",
		"meditacion": "Meditacion", "palma_interior": "Palma_interior", "toque_vital": "Toque_vital", "explosion_de_chi": "Explosion_de_chi", "mil_palmas": "Mil_palmas",
	},
	"ocio": ["Se_lame", "Taichi", "Practica", "Se_estira"], "del_cinto": "",
	"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_lame", "Taichi", "Practica", "Se_estira", "Dormido", "Se_duerme",
		"Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Meditacion", "Explosion_de_chi", "Herido"],
}

## El Bobtail japonés, el samurái, él y ella (herramientas/bobtail_juego.py). La katana va en el hueso Mandoble y la vaina (Vaina) en la cadera. Sus cortes y sus efectos están en
## juego3d/habilidades/recetas_bobtail.gd, así que no deja estela. Lo que suena y qué gestos llevan piezas sueltas viene en su datos.json.
const BOBTAIL_HABILIDADES := {
	"tajo_del_cerezo": "Tajo_del_cerezo", "corte_en_cruz": "Corte_en_cruz", "corte_ascendente": "Corte_ascendente", "hoja_de_luna": "Hoja_de_luna",
	"tormenta_de_cerezos": "Tormenta_de_cerezos", "guardia_de_acero": "Guardia_de_acero", "kiai": "Kiai", "contragolpe": "Contragolpe",
	"postura_de_la_grulla": "Postura_de_la_grulla", "voluntad_inquebrantable": "Voluntad_inquebrantable", "paso_fugaz": "Paso_fugaz", "onda_de_filo": "Onda_de_filo",
	"filo_de_viento": "Filo_de_viento", "mil_filos": "Mil_filos", "duelo_de_honor": "Duelo_de_honor",
}
const BOBTAIL_CLAVADO := ["Cae", "Caido", "Levanta", "Victoria", "Carino", "Baile", "Planta", "Recoge", "Risa", "Saludo", "Tristeza", "Sorpresa", "Se_lame", "Moneda", "Pule", "Se_estira", "Se_sienta",
	"Sentado", "Se_para", "Se_duerme", "Dormido", "Despierta", "Monta", "Monta_corre"]      # aquí la tiene en la vaina, en el suelo o en la otra mano
const BOBTAIL_CON_CARA := ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_lame", "Moneda", "Pule", "Se_estira", "Dormido", "Se_duerme",
	"Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Kiai", "Postura_de_la_grulla", "Voluntad_inquebrantable", "Duelo_de_honor", "Herido"]

## El Siamés, el monje, él y ella (herramientas/siames_juego.py). Pelea con los puños, los codos, las rodillas y las patas: no hay hoja ni punta (punos), y sin los puños
## puestos pega igual. Sus golpes y sus quince habilidades se dibujan en juego3d/habilidades/recetas_siames.gd. Lo que suena lo trae su datos.json.
const SIAMES_OCIO := ["Se_lame", "Habla", "Coco", "Wai_kru", "Se_estira"]
const SIAMES_CON_CARA := ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_lame", "Habla", "Coco", "Wai_kru", "Se_estira", "Dormido",
	"Se_duerme", "Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Meditacion", "Toque_vital", "Explosion_de_chi", "Herido"]

## El Angora, el clérigo, él y ella (herramientas/angora2_juego.py). Su arma, un bastón, va en el hueso Mandoble como la de todos, y su magia sale de la mano libre (mano). Sus milagros y su
## golpe se dibujan en juego3d/habilidades/recetas_angora_clerigo.gd. Lo que suena, qué gestos llevan piezas sueltas y en cuáles deja el bastón parado solo lo trae su datos.json.
const ANGORA_MILAGROS := {
	"luz_curativa": "Luz_curativa", "circulo_de_luz": "Circulo_de_luz", "bendicion": "Bendicion", "oracion": "Oracion", "renacer": "Renacer",
	"escudo_de_luz": "Escudo_de_luz", "purificar": "Purificar", "luz_cegadora": "Luz_cegadora", "barrera_sagrada": "Barrera_sagrada", "santuario": "Santuario",
	"rayo_sagrado": "Rayo_sagrado", "martillo_de_luz": "Martillo_de_luz", "chispas_santas": "Chispas_santas", "estrella_fugaz": "Estrella_fugaz", "juicio": "Juicio",
}
const ANGORA_SALE := {"Luz_curativa": 0.80, "Oracion": 1.50}          # en qué segundo sale lo que se carga; lo demás, a los 0,20
const ANGORA_CON_CARA := ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_lame", "Se_peina", "Se_estira", "Dormido", "Se_duerme", "Despierta",
	"Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Herido", "Luz_curativa", "Bendicion", "Oracion", "Renacer", "Santuario"]

## La Labradora, la bruja (herramientas/labrador_juego.py); él tiene otro diseño, más abajo en PROPIO. Su báculo va en el hueso Mandoble como el arma de todos, y su magia sale de la mano libre (mano) o de la luna del báculo. Sus
## maleficios y su golpe se dibujan en juego3d/habilidades/recetas_labrador_brujo.gd. Lo que suena, qué gestos llevan piezas sueltas y en cuáles deja el báculo parado solo lo trae su datos.json.
const LABRADOR_MALEFICIOS := {
	"orbe_sombrio": "Orbe_sombrio", "garras_del_abismo": "Garras_del_abismo", "rayo_oscuro": "Rayo_oscuro", "vacio": "Vacio", "eclipse": "Eclipse",
	"maldicion_de_pulgas": "Maldicion_de_pulgas", "mirada_de_piedra": "Mirada_de_piedra", "mal_de_ojo": "Mal_de_ojo", "plaga": "Plaga", "maldicion_ancestral": "Maldicion_ancestral",
	"hueso_fantasma": "Hueso_fantasma", "sello_de_piedra": "Sello_de_piedra", "espiritu_guardian": "Espiritu_guardian", "aullido_fantasma": "Aullido_fantasma", "manada_espectral": "Manada_espectral",
}
const LABRADOR_SALE := {               # en qué segundo sale lo que se carga; lo demás, a los 0,20
	"Orbe_sombrio": 0.60, "Garras_del_abismo": 0.60, "Rayo_oscuro": 0.60, "Mal_de_ojo": 0.60, "Vacio": 1.0, "Mirada_de_piedra": 1.0, "Plaga": 1.0, "Eclipse": 1.5, "Maldicion_ancestral": 1.5, "Manada_espectral": 1.5,
}
const LABRADOR_CON_CARA := ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_rasca", "Se_sacude", "Se_estira", "Dormido", "Se_duerme", "Despierta",
	"Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Herido", "Maldicion_de_pulgas", "Mirada_de_piedra", "Mal_de_ojo", "Plaga", "Maldicion_ancestral", "Aullido_fantasma", "Manada_espectral"]

## El Beagle, el rastreador, él y ella (herramientas/beagle_juego.py). Su arma cambia de forma con la rama de la última habilidad (modos): la escopeta y el rifle van en la mano derecha, en el hueso
## Mandoble como el arma de todos; las dos pistolas, ahí y en PistolaD, y con ellas se para, camina y pega a su manera (los clips que terminan en _p). Sus tiros se dibujan en
## juego3d/habilidades/recetas_beagle_rastreador.gd. Lo que suena, qué gestos llevan piezas sueltas y en cuáles deja el arma en el suelo lo trae su datos.json.
## junta: los gestos en que el arma se arma sola como escopeta: con una pistola en cada mano no se puede rascar.
const BEAGLE_HABILIDADES := {
	"virote_certero": "Escopetazo", "rafaga": "Rafaga", "disparo_doble": "Doble", "virote_perforante": "Perforante", "disparo_de_caceria": "Aliento",
	"cepo": "Rodilla", "red": "Plomo", "boleadora": "Eagle", "trampa_de_humo": "Cegadora", "campo_minado": "Danza",
	"marcar_presa": "Mira", "aullido_de_caceria": "Supresion", "mordisco": "Culatazo", "persecucion_salvaje": "Alto_calibre", "jauria": "Tiro_cabeza",
}
const BEAGLE_GESTOS := ["Saludo", "Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Victoria", "Baile", "Planta", "Recoge", "Se_rasca", "Se_sacude", "Rastrea", "Galleta", "Petalo", "Se_estira",
	"Se_sienta", "Sentado", "Se_para", "Se_duerme", "Dormido", "Despierta"]
const BEAGLE_MODOS := {
	"": {"clips": ["Escopetazo", "Rafaga", "Doble", "Perforante", "Aliento"]},
	"rifle": {"clips": ["Mira", "Supresion", "Culatazo", "Alto_calibre", "Tiro_cabeza", "Apunta"], "junta": BEAGLE_GESTOS},
	"pistolas": {
		"clips": ["Rodilla", "Plomo", "Eagle", "Cegadora", "Danza"], "junta": BEAGLE_GESTOS,
		"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Mandoble"], ["HombroD", "BrazoD", "AntebrazoD", "ManoD", "PistolaD"]],
		"otras": {"Idle": "Idle_p", "Guardia": "Guardia_p", "Caminar": "Caminar_p", "Correr": "Correr_p", "Salto": "Salto_p", "Aire": "Aire_p", "Aterriza": "Aterriza_p", "Monta": "Monta_p",
			"Monta_corre": "Monta_corre_p", "Impacto": "Impacto_p", "Impacto_fuerte": "Impacto_fuerte_p", "Ataque1": "Ataque1_p", "Ataque2": "Ataque2_p", "Ataque3": "Ataque3_p",
			"Aturdido": "Aturdido_p", "Cae": "Cae_p", "Caido": "Caido_p", "Levanta": "Levanta_p", "Herido": "Herido_p"},
	},
}
const BEAGLE_CON_CARA := ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_rasca", "Se_sacude", "Rastrea", "Se_estira", "Dormido", "Se_duerme", "Despierta",
	"Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Herido", "Aliento", "Danza", "Mira", "Apunta", "Tiro_cabeza"]

## Lo que cambia de un cuerpo a otro (lo que no dice, es lo de arriba, que es del Maine Coon macho). Las animaciones se llaman igual y duran lo mismo; las gracias
## y los efectos, no. alto: con las orejas, tal como está modelado · ocio: lo que hace si lo dejan solo · del_cinto: la gracia que necesita los pantalones puestos.
const PROPIO := {
	"gato_maine_coon_hembra": {
		"alto": 1.94, "ocio": ["Se_lame", "Se_afila", "Se_estira", "Acecha", "Caja"], "del_cinto": "Caja",
		"estelas": {
			"Ataque1": [[0.21, 0.43]], "Ataque2": [[0.24, 0.44]], "Ataque3": [[0.23, 0.36]], "Tajo_giratorio": [[0.17, 0.58]], "Torbellino": [[0.18, 1.62]],
			"Estocada": [[0.13, 0.25]], "Partidor": [[0.15, 0.26]], "Corte_del_rey": [[0.16, 0.40]], "Tajo_doble": [[0.13, 0.29], [0.35, 0.51]], "Aplastante": [[0.43, 0.54]],
		},
		"con_efectos": ["Aterriza", "Ataque3", "Partidor", "Aplastante", "Muro", "Fortaleza", "Aturdido", "Cae", "Caido", "Victoria", "Risa", "Enojo", "Tristeza",
			"Sorpresa", "Carino", "Orgullo", "Baile", "Caja", "Se_afila", "Acecha", "Dormido"],
		"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Caja", "Se_lame", "Se_afila", "Acecha", "Se_estira",
			"Dormido", "Se_duerme", "Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Aliento", "Grito", "Rugido", "Furia", "Herido", "Fortaleza"],
		"clavado": ["Baile", "Carino", "Caja", "Se_afila", "Se_estira", "Se_sienta", "Sentado", "Se_duerme", "Dormido", "Despierta", "Se_para", "Planta", "Recoge"],
		"piernas": ["Maine_Coon_H", "Cadera", "MusloD", "MusloI", "CanillaD", "CanillaI", "RodilleraD", "RodilleraI", "PieD", "PieI", "GarraD", "GarraI",
			"Faldon0", "Faldon1", "Faldon2", "Faldon3", "Faldon4", "Faldon5", "Faldon6", "Bolsa", "Cola0", "Cola1", "Cola2", "Cola3", "Cola4", "Cola5", "Cola6", "Cola7", "Cola8"],
		# los hace herramientas/maine_coon_hembra_sonidos.py
		"suena": {
			"Risa": [["mh_risa", 0.24]], "Enojo": [["mh_soplo", 0.10], ["mh_pisoton", 0.49], ["mh_hum", 0.86]], "Tristeza": [["mh_triste", 0.40], ["mh_carton", 1.12], ["mh_goteras", 1.50]],
			"Sorpresa": [["mh_susto", 0.03]], "Carino": [["mh_ronroneo", 0.50]], "Saludo": [["mh_hola", 0.25]], "Orgullo": [["mh_capa", 0.26], ["mh_destello", 1.56]],
			"Se_lame": [["mh_lame", 0.56]], "Se_afila": [["mh_afila", 0.68], ["mh_mira", 2.30]], "Se_estira": [["mh_bostezo", 0.90]], "Se_duerme": [["mh_bostezo", 0.05, 0.5]],
			"Acecha": [["mh_polilla", 0.15], ["mh_acecha", 1.34], ["mh_salta", 2.36], ["mh_estornudo", 3.92]],
			"Caja": [["mh_carton", 0.62], ["mh_caja", 1.48], ["mh_ronroneo", 2.05], ["mh_ups", 4.12], ["mh_carton", 5.46], ["mh_ejem", 6.06]],
			"Victoria": [["mh_victoria", 0.30]], "Baile": [["mh_baile", 0.0]], "Rugido": [["mh_bufido", 0.08]], "Grito": [["mh_llamado", 0.10]], "Furia": [["mh_furia", 0.05]],
			"Aliento": [["mh_aliento", 0.12]], "Fortaleza": [["mh_leona", 0.16]],
			"Ataque1": [["mh_esfuerzo1", 0.21, 0.25]], "Ataque2": [["mh_esfuerzo1", 0.21, 0.25]], "Ataque3": [["mh_esfuerzo2", 0.20, 0.65]], "Zarpazo1": [["mh_esfuerzo1", 0.08, 0.35]],
			"Partidor": [["mh_esfuerzo2", 0.08]], "Aplastante": [["mh_esfuerzo2", 0.36]], "Corte_del_rey": [["mh_esfuerzo2", 0.12]], "Estocada": [["mh_esfuerzo1", 0.14]], "Embestida": [["mh_esfuerzo2", 0.05]],
			"Tajo_doble": [["mh_esfuerzo1", 0.12], ["mh_esfuerzo1", 0.33]], "Tajo_giratorio": [["mh_esfuerzo1", 0.16]], "Pomo": [["mh_esfuerzo1", 0.14]], "Despierta": [["mh_susto", 0.02]], "Levanta": [["mh_levanta", 0.10]],
		},
	},
	"gato_mau_egipcio": {
		"alto": 1.777, "ocio": ["Se_lame", "Afina", "Pluma", "Se_estira"], "del_cinto": "", "del_arma": "Afina", "tira": true, "estelas": {}, "habilidades": MAU_HABILIDADES, "sale": {"Disparo_cargado": 1.50},
		"cadenas": [["HombroD", "BrazoD", "AntebrazoD", "ManoD", "Arco"]], "clavado": MAU_CLAVADO, "con_cara": MAU_CON_CARA + ["Pluma"], "piernas": [],
	},
	"gato_mau_egipcio_hembra": {
		"alto": 1.785, "ocio": ["Se_lame", "Afina", "Escarabajo", "Se_estira"], "del_cinto": "", "del_arma": "Afina", "tira": true, "estelas": {}, "habilidades": MAU_HABILIDADES, "sale": {"Disparo_cargado": 1.50},
		"cadenas": [["HombroD", "BrazoD", "AntebrazoD", "ManoD", "Arco"]], "clavado": MAU_CLAVADO, "con_cara": MAU_CON_CARA + ["Escarabajo"], "piernas": [],
	},
	"gato_gato_negro": {
		"alto": 1.777, "ocio": ["Se_lame", "Moneda", "Malabar", "Se_estira"], "del_cinto": "Moneda", "del_arma": "Malabar", "tajos": true, "se_borra": true, "estelas": {},
		"habilidades": NEGRO_HABILIDADES, "cadenas": NEGRO_CADENAS, "clavado": NEGRO_CLAVADO + ["Malabar"], "con_cara": NEGRO_CON_CARA + ["Malabar"], "piernas": [], "clases": {"monje": NEGRO_MONJE},
	},
	"gato_gato_negro_hembra": {
		"alto": 1.785, "ocio": ["Se_lame", "Moneda", "Cascabel", "Se_estira"], "del_cinto": "Moneda Cascabel", "tajos": true, "se_borra": true, "estelas": {},
		"habilidades": NEGRO_HABILIDADES, "cadenas": NEGRO_CADENAS, "clavado": NEGRO_CLAVADO + ["Cascabel"], "con_cara": NEGRO_CON_CARA + ["Cascabel"], "piernas": [], "clases": {"monje": NEGRO_MONJE},
	},
	"gato_gato_rubio": {
		"alto": 1.777, "ocio": ["Se_lame", "Moneda", "Pule", "Petalo", "Se_estira"], "del_cinto": "Moneda", "del_arma": "Pule Petalo", "tajos": true, "estelas": {},
		"habilidades": BOBTAIL_HABILIDADES, "clavado": BOBTAIL_CLAVADO + ["Petalo"], "con_cara": BOBTAIL_CON_CARA + ["Petalo"], "piernas": [],
	},
	"gato_gato_rubio_hembra": {
		"alto": 1.785, "ocio": ["Se_lame", "Moneda", "Pule", "Te", "Se_estira"], "del_cinto": "Moneda", "del_arma": "Pule", "tajos": true, "estelas": {},
		"habilidades": BOBTAIL_HABILIDADES, "clavado": BOBTAIL_CLAVADO + ["Te"], "con_cara": BOBTAIL_CON_CARA + ["Te"], "piernas": [],
	},
	"gato_siames": {
		"alto": 1.879, "alto_casco": 1.974, "ocio": SIAMES_OCIO, "del_cinto": "", "tajos": true, "punos": true, "estelas": {}, "habilidades": NEGRO_MONJE["habilidades"],
		"cadenas": [], "clavado": [], "con_cara": SIAMES_CON_CARA, "piernas": [],
	},
	"gato_siames_hembra": {
		"alto": 1.886, "ocio": SIAMES_OCIO, "del_cinto": "", "tajos": true, "punos": true, "estelas": {}, "habilidades": NEGRO_MONJE["habilidades"],
		"cadenas": [], "clavado": [], "con_cara": SIAMES_CON_CARA, "piernas": [],
	},
	"gato_angora": {
		"alto": 1.916, "alto_casco": 1.935, "ocio": ["Se_lame", "Se_peina", "Polilla", "Se_estira"], "del_cinto": "", "del_arma": "Polilla", "mano": "D",
		"habilidades": ANGORA_MILAGROS, "sale": ANGORA_SALE, "estelas": {}, "con_cara": ANGORA_CON_CARA + ["Polilla"], "piernas": [],
	},
	"gato_angora_hembra": {
		"alto": 1.914, "alto_casco": 1.879, "ocio": ["Se_lame", "Se_peina", "Vueltas", "Se_estira"], "del_cinto": "", "mano": "D",
		"habilidades": ANGORA_MILAGROS, "sale": ANGORA_SALE, "estelas": {}, "con_cara": ANGORA_CON_CARA + ["Vueltas"], "piernas": [],
	},
	"perro_labrador_hembra": {
		"alto": 1.622, "alto_casco": 2.013, "ocio": ["Se_rasca", "Se_sacude", "Polilla", "Se_estira"], "del_cinto": "", "del_arma": "Polilla", "mano": "D",
		"habilidades": LABRADOR_MALEFICIOS, "sale": LABRADOR_SALE, "estelas": {}, "con_cara": LABRADOR_CON_CARA + ["Polilla"], "piernas": [],
	},
	"perro_beagle": {
		"alto": 1.636, "alto_casco": 2.092, "ocio": ["Se_rasca", "Se_sacude", "Rastrea", "Galleta", "Se_estira"], "del_cinto": "", "mano": "I",
		"habilidades": BEAGLE_HABILIDADES, "carga": {"jauria": "Apunta"}, "modos": BEAGLE_MODOS, "estelas": {}, "con_cara": BEAGLE_CON_CARA + ["Galleta"], "piernas": [],
	},
	"perro_beagle_hembra": {
		"alto": 1.626, "alto_casco": 2.228, "ocio": ["Se_rasca", "Se_sacude", "Rastrea", "Petalo", "Se_estira"], "del_cinto": "", "mano": "I",
		"habilidades": BEAGLE_HABILIDADES, "carga": {"jauria": "Apunta"}, "modos": BEAGLE_MODOS, "estelas": {}, "con_cara": BEAGLE_CON_CARA + ["Petalo"], "piernas": [],
	},
	# El Esfinge, el mago (herramientas/esfinge_juego.py). Su arma, un bastón, va en el hueso Mandoble como la de todos, y su magia sale de la mano libre (mano).
	# Lo que suena y las animaciones con efectos los trae su datos.json ·
	# sale: en qué segundo de cada animación se suelta el hechizo. Los que se cargan empiezan con la carga (cargar) y llegan ahí justo cuando el juego lo lanza.
	"gato_esfinge": {
		"alto": 1.895, "alto_casco": 1.96, "ocio": ["Se_lame", "Estudia", "Chispita", "Se_estira"], "del_cinto": "Estudia", "mano": "D",
		"habilidades": HECHIZOS, "sale": SALE_HECHIZO, "estelas": {},
		"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_lame", "Estudia", "Chispita", "Se_estira", "Dormido", "Se_duerme",
			"Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Herido"],
		"clavado": ["Baile", "Carino", "Estudia", "Chispita", "Se_estira", "Se_sienta", "Sentado", "Se_para", "Se_duerme", "Dormido", "Despierta", "Planta", "Recoge"],
		"piernas": PIERNAS_ESFINGE,
	},
	"gato_esfinge_hembra": {
		"alto": 1.928, "alto_casco": 2.0, "ocio": ["Se_lame", "Estudia", "Loto", "Se_estira"], "del_cinto": "Estudia", "mano": "D",
		"habilidades": HECHIZOS, "sale": SALE_HECHIZO, "estelas": {},
		"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_lame", "Estudia", "Loto", "Se_estira", "Dormido", "Se_duerme",
			"Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Herido"],
		"clavado": ["Baile", "Carino", "Estudia", "Loto", "Se_estira", "Se_sienta", "Sentado", "Se_para", "Se_duerme", "Dormido", "Despierta", "Planta", "Recoge"],
		"piernas": PIERNAS_ESFINGE,
	},
	# El Rottweiler, el herrero (herramientas/rottweiler_juego.py). Pelea con dos hachas: la derecha es el hueso Mandoble, como el arma de todos, y la izquierda, Hacha2. El fuego que
	# dejan sus filos y sus quince habilidades de Berserker están en juego3d/habilidades/recetas_yunta.gd. Lo que suena, qué gestos llevan piezas sueltas y en cuáles tiene las hachas en
	# el suelo lo trae su datos.json · estelas: cuándo se le ponen al rojo los filos · brasas (datos.json): el pelo de fuego se le enciende con la Furia de cada animación, y también
	# mientras menos vida le queda · del_pecho: la gracia que necesita la armadura, porque ahí va el horno.
	"perro_rottweiler": {
		"alto": 1.583, "alto_casco": 1.905, "ancho": 1.95, "ocio": ["Afila", "Secreto", "Se_estira"], "del_cinto": "Secreto", "del_arma": "Afila", "del_pecho": "Secreto", "tajos": true,
		"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Mandoble"], ["HombroD", "BrazoD", "AntebrazoD", "ManoD", "Hacha2"]],
		"rodea": {"Mandoble": Vector3(-1.0, 0.10, 0.30), "Hacha2": Vector3(1.0, 0.10, 0.30)},
		"habilidades": {
			"doble_hachazo": "Doble_hachazo", "torbellino_de_hachas": "Torbellino", "hachazo_de_lado": "De_lado", "hacha_voladora": "Voladora", "ejecutar": "Ejecutar",
			"rabia": "Rabia", "salto_furioso": "Salto_furioso", "cabezazo": "Cabezazo", "pisoton_furioso": "Pisoton", "frenesi": "Frenesi",
			"grunido": "Grunido", "segundo_aire": "Segundo_aire", "rugido_de_reto": "Reto", "aguante_de_hierro": "Hierro", "imparable": "Imparable",
		},
		"estelas": {
			"Ataque1": [[0.085, 0.185], [0.420, 0.545]], "Ataque2": [[0.082, 0.200], [0.415, 0.540]], "Ataque3": [[0.085, 0.200], [0.405, 0.520]], "Doble_hachazo": [[0.130, 0.430]],
			"Torbellino": [[0.110, 0.800]], "De_lado": [[0.130, 0.315]], "Voladora": [[0.130, 0.930]], "Ejecutar": [[0.360, 0.560]], "Salto_furioso": [[0.300, 0.560]],
			"Frenesi": [[0.180, 1.100]], "Rabia": [[0.480, 1.200]], "Imparable": [[0.780, 1.200]],
		},
		"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Afila", "Secreto", "Se_estira", "Dormido", "Se_duerme", "Despierta", "Aturdido", "Cae", "Caido",
			"Levanta", "Impacto", "Impacto_fuerte", "Herido", "Rabia", "Frenesi", "Imparable", "Grunido", "Segundo_aire", "Reto", "Hierro"],
		"piernas": [],
	},
	# El Mastín tibetano (herramientas/mastin_tibetano_juego.py). Su arma son dos cosas: la maza (el hueso Mandoble, como el arma de todos) y la puerta (Puerta).
	# clavado: acá tiene la puerta y la maza plantadas en el suelo · rodea: al levantarla o plantarla, la maza da la vuelta por afuera (su eje, y hacia dónde) ·
	# del_arma: la gracia que necesita la puerta · habilidades: qué animación hace con cada una · cadenas: del torso a cada cosa que lleva en la mano ·
	# alas: cuánto se le mueven los adornos legendarios (son guirnaldas, no alas) · alto_casco: hasta la punta de la cumbre · ancho: lo que ocupa de lado a lado al
	# girar, con la puerta y la maza, en bloques (visor.gd: que entre entero en una carta angosta)
	"perro_mastin_tibetano": {
		"alto": 1.75, "alto_casco": 2.0, "ancho": 2.2, "ocio": ["Se_sacude", "Hueso", "Mirilla", "Se_rasca", "Se_estira"], "del_cinto": "Hueso", "del_arma": "Mirilla", "alas": 0.30,
		"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Mandoble"], ["HombroD", "BrazoD", "AntebrazoD", "ManoD", "Puerta"]],
		"habilidades": {
			"portazo": "Portazo", "puerta_voladora": "Voladora", "echar_la_tranca": "Tranca", "aldabazo": "Aldabazo", "cinco_portazos": "Cinco",
			"mazazo_en_cruz": "Cruz", "luz_del_farol": "Farol", "pisoton_de_luz": "Pisoton", "gran_cruz": "Gran_cruz", "cae_la_cumbre": "Cumbre",
			"provocar": "Provocar", "cordada": "Cordada", "refugio": "Refugio", "sacrificio": "Sacrificio", "canto_de_la_montana": "Canto",
		},
		"estelas": {"Ataque1": [[0.21, 0.37]], "Ataque3": [[0.20, 0.37]], "Cruz": [[0.12, 0.25], [0.33, 0.52]], "Cumbre": [[0.98, 1.14]]},
		"con_efectos": ["Aterriza", "Ataque3", "Portazo", "Provocar", "Voladora", "Tranca", "Aldabazo", "Cinco", "Pisoton", "Gran_cruz", "Cumbre", "Refugio", "Canto", "Aturdido", "Cae", "Caido", "Levanta", "Victoria", "Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Se_sacude", "Hueso", "Mirilla", "Se_sienta", "Dormido"],
		"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_sacude", "Hueso", "Mirilla", "Se_rasca", "Se_estira", "Dormido", "Se_duerme",
			"Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Provocar", "Voladora", "Tranca", "Aldabazo", "Farol", "Gran_cruz", "Cumbre", "Cordada", "Sacrificio", "Canto", "Herido"],
		"clavado": ["Idle", "Herido", "Saludo", "Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Victoria", "Aterriza", "Levanta", "Se_sacude", "Hueso", "Mirilla",
			"Se_rasca", "Se_estira", "Se_sienta", "Sentado", "Se_para", "Se_duerme", "Dormido", "Despierta"],
		"rodea": {"Mandoble": Vector3(-1.0, 0.10, 0.30)},
		"piernas": ["Mastin_Tibetano", "Cadera", "MusloD", "MusloI", "CanillaD", "CanillaI", "RodilleraD", "RodilleraI", "PieD", "PieI", "GarraD", "GarraI",
			"Faldon0", "Faldon1", "Faldon2", "Faldon3", "Faldon4", "Faldon5", "FaldonM", "Bolsa", "HuesoB", "Llave", "Cola0", "Cola1", "Cola2", "Cola3", "Cola4", "Cola5", "Cola6", "Cola7", "Cola8",
			"Pluma1", "Pluma2", "Pluma3", "Pluma4", "Pluma5", "Pluma6", "Pluma7", "Pluma8"],
		# los hace herramientas/mastin_tibetano_sonidos.py
		"suena": {
			"Saludo": [["mt_hola", 0.27]], "Risa": [["mt_risa", 0.22]], "Enojo": [["mt_grune", 0.10], ["mt_maza", 0.50], ["mt_maza", 0.94], ["mt_ladra", 1.28]], "Tristeza": [["mt_triste", 0.85]],
			"Sorpresa": [["mt_susto", 0.03]], "Carino": [["mt_carino", 0.90]], "Orgullo": [["mt_cumbre", 0.35]], "Victoria": [["mt_victoria", 0.28]], "Baile": [["mt_baile", 0.0]],
			"Se_sacude": [["mt_sacude", 0.70]], "Hueso": [["mt_hueso", 1.62], ["mt_silba", 4.14]], "Mirilla": [["mt_puerta", 0.84], ["mt_eh", 1.45], ["mt_eh", 3.10], ["mt_puerta", 5.24]],
			"Se_rasca": [["mt_rasca", 0.46]], "Se_estira": [["mt_bostezo", 0.80]], "Se_duerme": [["mt_bostezo", 0.05, 0.5]], "Dormido": [["mt_ronca", 0.40]], "Despierta": [["mt_eh", 0.30]],
			"Provocar": [["mt_toc", 0.12]], "Voladora": [["mt_esfuerzo2", 0.18], ["mt_esfuerzo1", 1.30]], "Tranca": [["mt_grune", 0.36, 0.6]], "Aldabazo": [["mt_grune", 0.28]],
			"Cinco": [["mt_esfuerzo1", 0.10], ["mt_esfuerzo1", 0.36], ["mt_esfuerzo1", 0.62], ["mt_esfuerzo2", 0.86], ["mt_ladra", 1.16]], "Cruz": [["mt_esfuerzo1", 0.08], ["mt_esfuerzo2", 0.30]],
			"Farol": [["mt_abriga", 0.34]], "Pisoton": [["mt_esfuerzo2", 0.24]], "Gran_cruz": [["mt_jadea", 1.88]], "Cumbre": [["mt_alud", 0.16], ["mt_esfuerzo2", 0.98]],
			"Cordada": [["mt_esfuerzo1", 0.68], ["mt_eh", 1.12]], "Refugio": [["mt_grune", 0.24, 0.5]], "Sacrificio": [["mt_furia", 0.70]],
			"Ataque1": [["mt_esfuerzo1", 0.21, 0.25]], "Ataque2": [["mt_esfuerzo1", 0.21, 0.25]], "Ataque3": [["mt_esfuerzo2", 0.20, 0.65]], "Zarpazo1": [["mt_esfuerzo1", 0.08, 0.35]],
			"Portazo": [["mt_esfuerzo2", 0.10]],
			"Impacto_fuerte": [["mt_duele", 0.03, 0.6]], "Cae": [["mt_cae", 0.62]], "Levanta": [["mt_levanta", 0.10]],
		},
	},
	# El Labrador (herramientas/labrador_luna_juego.py), corazón de luna: el que siempre tiene hambre. De Brujo, su clase de siempre, lleva la luna que mordió en la punta del báculo (el
	# hueso Mandoble); de Chamán, un bastón de raíz; de Rastreador, un trabuco, un rifle con lupa o dos bizcocheras que disparan galletas. Lo que dibujan sus habilidades está en
	# juego3d/habilidades/recetas_labrador_luna.gd y recetas_labrador_luna_clases.gd. clavado y enfundado salen de datos.json. La hembra es otra: «perro_labrador_hembra».
	"perro_labrador": {
		"alto": 1.68, "alto_casco": 1.96, "ancho": 1.80, "ocio": ["Olfatea", "Cava", "Comparte", "Pide", "Se_sacude", "Se_estira"], "del_cinto": "", "del_arma": "", "alas": 0.30, "piernas": [],
		"rodea": {"Mandoble": Vector3(-1.0, 0.10, 0.30)},
		"habilidades": {
			"orbe_sombrio": "Orbe", "garras_del_abismo": "Garras", "rayo_oscuro": "Rayo", "vacio": "Vacio", "eclipse": "Eclipse", "maldicion_de_pulgas": "Pulgas", "mirada_de_piedra": "Mirada",
			"mal_de_ojo": "Mal_ojo", "plaga": "Plaga", "maldicion_ancestral": "Ancestral", "hueso_fantasma": "Hueso", "sello_de_piedra": "Sello", "espiritu_guardian": "Guardian",
			"aullido_fantasma": "Aullido", "manada_espectral": "Manada",
		},
		"carga": {"orbe_sombrio": "Canta", "garras_del_abismo": "Canta", "rayo_oscuro": "Canta", "vacio": "Canta", "eclipse": "Canta", "mirada_de_piedra": "Canta", "mal_de_ojo": "Canta",
			"plaga": "Canta", "maldicion_ancestral": "Canta", "manada_espectral": "Canta"},
		"estelas": {"Ataque1": [[0.25, 0.36]]},
		"con_efectos": ["Aterriza", "Ataque1", "Ataque2", "Ataque3", "Canta", "Orbe", "Garras", "Rayo", "Vacio", "Eclipse", "Pulgas", "Mirada", "Mal_ojo", "Plaga", "Ancestral", "Hueso", "Sello", "Guardian",
			"Aullido", "Manada", "Aturdido", "Cae", "Caido", "Levanta", "Victoria", "Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Se_sacude", "Olfatea", "Cava", "Comparte",
			"Se_sienta", "Dormido"],
		"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_sacude", "Se_estira", "Olfatea", "Cava", "Comparte", "Pide", "Investiga", "Dormido",
			"Se_duerme", "Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Herido", "Ataque2", "Ataque3", "Canta", "Orbe", "Garras", "Rayo", "Vacio", "Eclipse", "Pulgas",
			"Mirada", "Mal_ojo", "Plaga", "Ancestral", "Hueso", "Sello", "Guardian", "Aullido", "Manada", "Toque", "Semilla", "Espiritu", "Lluvia", "Tormenta", "Furia_roble", "Bosque", "Apunta", "Mira",
			"Aliento", "Tiro_cabeza", "Eagle", "Cegadora", "Danza"],
		# los hace herramientas/labrador_luna_sonidos.py; los gr_ (el agua, las raíces) son los del Golden
		"suena": {
			"Idle": [["lb_huele", 1.10, 0.5]],
			"Saludo": [["lb_hola", 0.23]], "Risa": [["lb_risa", 0.22]], "Enojo": [["lb_enojo", 0.24]], "Tristeza": [["lb_triste", 0.42]], "Sorpresa": [["lb_susto", 0.05]],
			"Carino": [["lb_carino", 0.66]], "Orgullo": [["lb_orgullo", 0.72]], "Victoria": [["lb_victoria", 0.30]], "Baile": [["lb_baile", 0.0]],
			"Olfatea": [["lb_rastro", 0.35]], "Cava": [["lb_cava", 1.22]], "Comparte": [["lb_comparte", 0.45]], "Pide": [["lb_pide", 0.35]], "Se_sacude": [["lb_sacude", 0.32]],
			"Se_estira": [["lb_bostezo", 1.30]], "Se_sienta": [["lb_sienta", 0.72]], "Se_duerme": [["lb_bostezo", 0.05, 0.5]], "Dormido": [["lb_sueno", 0.10]], "Despierta": [["lb_despierta", 0.10]],
			"Ataque1": [["lb_martillo", 0.24], ["lb_esfuerzo1", 0.20, 0.25]], "Ataque2": [["lb_barrigazo", 0.24], ["lb_esfuerzo1", 0.20, 0.25]], "Ataque3": [["lb_muerde", 0.20]],
			"Zarpazo1": [["lb_esfuerzo1", 0.10, 0.35]], "Impacto": [["lb_duele", 0.03, 0.2]], "Impacto_fuerte": [["lb_duele", 0.03, 0.7]], "Aturdido": [["lb_mareo", 0.30, 0.5]],
			"Cae": [["lb_cae", 0.50]], "Levanta": [["lb_levanta", 0.24]], "Herido": [["lb_uf", 0.30, 0.35]], "Aterriza": [["lb_esfuerzo2", 0.06, 0.35]],
			"Canta": [["lb_conjura", 0.0]], "Orbe": [["lb_orbe", 0.14]], "Garras": [["lb_garras", 0.06]], "Rayo": [["lb_rayo", 0.14]], "Vacio": [["lb_vacio", 0.10]], "Eclipse": [["lb_eclipse", 0.20]],
			"Pulgas": [["lb_pulgas", 0.02]], "Mirada": [["lb_mirada", 0.10]], "Mal_ojo": [["lb_mal_ojo", 0.14]], "Plaga": [["lb_plaga", 0.16]], "Ancestral": [["lb_ancestral", 0.20]], "Hueso": [["lb_hueso", 0.12]],
			"Sello": [["lb_sello", 0.18]], "Guardian": [["lb_guardian", 0.14]], "Aullido": [["lb_aullido", 0.14]], "Manada": [["lb_manada", 0.18]],
		},
		"clases": {
			"chaman": {
				"alto_casco": 2.02,
				"habilidades": {
					"totem_de_vida": "Totem", "toque_sanador": "Toque", "semilla_de_vida": "Semilla", "circulo_ancestral": "Circulo", "gran_espiritu": "Espiritu",
					"espiritu_del_rio": "Pez", "lluvia_sanadora": "Lluvia", "ola": "Marea", "torrente": "Torrente", "tormenta_del_espiritu": "Tormenta",
					"raices_atrapantes": "Raices", "piel_de_roble": "Roble", "espinas_del_bosque": "Espinas", "furia_del_roble": "Furia_roble", "bosque_vivo": "Bosque",
				},
				"carga": {"toque_sanador": "Canta"},
				"estelas": {"Circulo": [[0.12, 0.56]], "Pez": [[0.10, 0.22]], "Furia_roble": [[0.52, 0.62]]},
				"con_efectos": ["Totem", "Toque", "Semilla", "Circulo", "Espiritu", "Pez", "Lluvia", "Marea", "Torrente", "Tormenta", "Raices", "Roble", "Espinas", "Furia_roble", "Bosque"],
				"suena": {
					"Canta": [["lb_reza", 0.0]], "Totem": [["gr_totem", 0.18], ["lb_reza", 0.10]], "Toque": [["gr_toque", 0.17]], "Semilla": [["gr_semilla", 0.06]], "Circulo": [["gr_circulo", 0.09]],
					"Espiritu": [["lb_aullido", 0.20]], "Pez": [["gr_pez", 0.10], ["lb_raspa", 0.18]], "Lluvia": [["gr_lluvia", 0.12]], "Marea": [["gr_ola", 0.06]], "Torrente": [["gr_torrente", 0.18]],
					"Tormenta": [["gr_tormenta", 0.14]], "Raices": [["gr_raices", 0.12], ["lb_esfuerzo2", 0.36]], "Roble": [["gr_roble", 0.20]], "Espinas": [["gr_espinas", 0.18], ["lb_muerde", 0.10]],
					"Furia_roble": [["lb_huesote", 0.36], ["lb_esfuerzo2", 0.30]], "Bosque": [["gr_bosque", 0.36]],
				},
			},
			"rastreador": {
				"alto_casco": 1.80, "ocio": ["Investiga", "Olfatea", "Cava", "Comparte", "Pide", "Se_sacude", "Se_estira"],
				"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Escopeta"]], "rodea": {"Escopeta": Vector3(-1.0, 0.10, 0.30)},
				"otras": {"Idle": "Idle_r", "Guardia": "Guardia_r", "Caminar": "Caminar_r", "Correr": "Correr_r", "Salto": "Salto_r", "Aire": "Aire_r", "Aterriza": "Aterriza_r", "Monta": "Monta_r",
					"Monta_corre": "Monta_corre_r", "Impacto": "Impacto_r", "Impacto_fuerte": "Impacto_fuerte_r", "Ataque1": "Ataque1_r", "Ataque2": "Ataque2_r", "Ataque3": "Ataque3_r"},
				# con las dos bizcocheras anda con las manos libres, y las saca para pelear
				"modos": {"": {"clips": ["Escopetazo", "Rafaga", "Doble", "Perforante", "Aliento"]}, "rifle": {"clips": ["Mira", "Supresion", "Culatazo", "Alto_calibre", "Tiro_cabeza", "Apunta"]}, "pistolas": {
					"clips": ["Rodilla", "Plomo", "Eagle", "Cegadora", "Danza"], "manos_libres": true,
					"cadenas": [["HombroD", "BrazoD", "AntebrazoD", "ManoD", "PistolaD"], ["HombroI", "BrazoI", "AntebrazoI", "ManoI", "PistolaI"]], "rodea": {}, "clavado": "enfundado",
					"otras": {"Idle": "Libre", "Guardia": "Guardia_p", "Caminar": "Caminar_libre", "Correr": "Correr_libre", "Impacto": "Impacto_p", "Impacto_fuerte": "Impacto_fuerte_p", "Ataque1": "Ataque1_p",
						"Ataque2": "Ataque2_p", "Ataque3": "Ataque3_p", "Salto": "Salto", "Aire": "Aire", "Aterriza": "Aterriza", "Monta": "Monta", "Monta_corre": "Monta_corre", "Herido": "Guardia_libre"}}},
				"habilidades": {
					"virote_certero": "Escopetazo", "rafaga": "Rafaga", "disparo_doble": "Doble", "virote_perforante": "Perforante", "disparo_de_caceria": "Aliento",
					"cepo": "Rodilla", "red": "Plomo", "boleadora": "Eagle", "trampa_de_humo": "Cegadora", "campo_minado": "Danza",
					"marcar_presa": "Mira", "aullido_de_caceria": "Supresion", "mordisco": "Culatazo", "persecucion_salvaje": "Alto_calibre", "jauria": "Tiro_cabeza",
				},
				"carga": {"jauria": "Apunta"},
				"estelas": {"Culatazo": [[0.12, 0.26]]},
				"con_efectos": ["Ataque1", "Ataque2", "Escopetazo", "Rafaga", "Doble", "Perforante", "Aliento", "Mira", "Supresion", "Alto_calibre", "Tiro_cabeza", "Rodilla", "Plomo", "Eagle", "Cegadora", "Danza", "Investiga"],
				"suena": {
					"Investiga": [["lb_investiga", 0.40]],
					"Escopetazo": [["lb_carga", 0.52]], "Rafaga": [["lb_carga", 0.86]], "Doble": [["lb_carga", 0.66]], "Perforante": [["lb_carga", 0.58]], "Aliento": [["lb_pica", 0.36]],
					"Mira": [["lb_busca", 0.10]], "Culatazo": [["lb_esfuerzo2", 0.12], ["lb_muerde", 0.06]], "Supresion": [["lb_carga", 0.56]], "Alto_calibre": [["lb_esfuerzo2", 0.24], ["lb_carga", 0.70]],
					"Tiro_cabeza": [["lb_probo", 0.60]], "Apunta": [["lb_quieto", 0.10]],
					"Rodilla": [["gr_gira_pistolas", 0.46]], "Eagle": [["lb_probo", 0.96]], "Cegadora": [["gr_gira_pistolas", 0.60]], "Danza": [["lb_mareo", 2.02]], "Plomo": [["lb_probo", 1.22]],
					"Ataque1": [], "Ataque2": [], "Ataque3": [],
				},
			},
		},
	},
	# El Golden Retriever (herramientas/golden_retriever_juego.py). De Chamán, su arma es el bastón (el hueso Mandoble). Sus otras dos clases traen lo suyo en un archivo
	# aparte, con ropa, armas y animaciones: "clases" dice lo que cambia de acá. clavado y enfundado salen de datos.json.
	# otras: las animaciones de siempre que en esa clase son otras: "Guardia" hace la que se llama Guardia_g · boca: de dónde sale el tiro (datos.json, "bocas")
	"perro_golden_retriever": {
		"alto": 1.66, "alto_casco": 1.90, "ancho": 1.62, "ocio": ["Se_sacude", "Perdidas", "Palo", "Juega", "Mariposa", "Se_estira"], "del_cinto": "Perdidas", "del_arma": "Palo", "alas": 0.45,
		"rodea": {"Mandoble": Vector3(-1.0, 0.10, 0.30)},
		"habilidades": {
			"totem_de_vida": "Totem", "toque_sanador": "Toque", "semilla_de_vida": "Semilla", "circulo_ancestral": "Circulo", "gran_espiritu": "Espiritu",
			"espiritu_del_rio": "Pez", "lluvia_sanadora": "Lluvia", "ola": "Marea", "torrente": "Torrente", "tormenta_del_espiritu": "Tormenta",
			"raices_atrapantes": "Raices", "piel_de_roble": "Roble", "espinas_del_bosque": "Espinas", "furia_del_roble": "Furia_roble", "bosque_vivo": "Bosque",
		},
		"carga": {"toque_sanador": "Canta"},
		"estelas": {"Ataque1": [[0.17, 0.34]], "Ataque2": [[0.18, 0.40]], "Ataque3": [[0.20, 0.36]], "Circulo": [[0.12, 0.56]], "Pez": [[0.10, 0.22]], "Furia_roble": [[0.52, 0.62]]},
		"con_efectos": ["Aterriza", "Ataque3", "Canta", "Totem", "Toque", "Semilla", "Circulo", "Espiritu", "Pez", "Lluvia", "Marea", "Torrente", "Tormenta", "Raices", "Roble", "Espinas",
			"Furia_roble", "Bosque", "Aturdido", "Cae", "Caido", "Levanta", "Victoria", "Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Se_sacude", "Perdidas",
			"Palo", "Juega", "Mariposa", "Se_sienta", "Dormido"],
		"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Se_sacude", "Perdidas", "Palo", "Juega", "Mariposa", "Pato", "Se_estira", "Dormido",
			"Se_duerme", "Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Herido", "Canta", "Toque", "Semilla", "Espiritu", "Lluvia", "Tormenta", "Furia_roble",
			"Bosque", "Silbato", "Redada", "Arresto", "Fortin", "Bandera", "Apunta", "Mira", "Aliento", "Tiro_cabeza", "Eagle", "Cegadora", "Danza"],
		"piernas": ["Golden_Retriever", "Cadera", "MusloD", "MusloI", "CanillaD", "CanillaI", "RodilleraD", "RodilleraI", "PieD", "PieI", "GarraD", "GarraI", "Cinto",
			"Faldon0", "Faldon1", "Faldon2", "Faldon3", "Faldon4", "Faldon5", "FaldonM", "Bolsa", "Calabaza", "Cordones", "Pato", "Cuerno", "Cola*", "Pluma*", "Falda*"],
		# los hace herramientas/golden_retriever_sonidos.py
		"suena": {
			"Saludo": [["gr_hola", 0.23]], "Risa": [["gr_risa", 0.22]], "Enojo": [["gr_grune", 0.24]], "Tristeza": [["gr_triste", 0.42]], "Sorpresa": [["gr_susto", 0.05]],
			"Carino": [["gr_carino", 0.66]], "Orgullo": [["gr_orgullo", 0.44]], "Victoria": [["gr_victoria", 0.30]], "Baile": [["gr_baile", 0.0]],
			"Se_sacude": [["gr_sacude", 0.32]], "Perdidas": [["gr_busca", 0.34], ["gr_tuyo", 1.00], ["gr_tuyo", 1.70], ["gr_nada", 2.26], ["gr_busca", 2.62], ["gr_risita", 4.22], ["gr_busca", 5.00]],
			"Palo": [["gr_ruega", 0.60], ["gr_tuyo", 1.52], ["gr_ruega", 2.06], ["gr_carino", 3.24]], "Juega": [["gr_ladra", 0.58], ["gr_brinco", 1.12], ["gr_brinco", 1.76]],
			"Mariposa": [["gr_mariposa", 1.20], ["gr_achis", 2.92]], "Se_estira": [["gr_bostezo", 1.30]], "Se_sienta": [["gr_sienta", 0.72]], "Se_duerme": [["gr_bostezo", 0.05, 0.5]],
			"Dormido": [["gr_sueno", 0.10]], "Despierta": [["gr_despierta", 0.10]],
			"Totem": [["gr_totem", 0.18]], "Toque": [["gr_toque", 0.17]], "Semilla": [["gr_semilla", 0.06]], "Circulo": [["gr_circulo", 0.09]], "Espiritu": [["gr_aullido", 0.20]],
			"Pez": [["gr_pez", 0.10]], "Lluvia": [["gr_lluvia", 0.12]], "Marea": [["gr_ola", 0.06]], "Torrente": [["gr_torrente", 0.18]], "Tormenta": [["gr_tormenta", 0.14]],
			"Raices": [["gr_raices", 0.12]], "Roble": [["gr_roble", 0.20]], "Espinas": [["gr_espinas", 0.18]], "Furia_roble": [["gr_tronco", 0.32]], "Bosque": [["gr_bosque", 0.36]],
			"Ataque1": [["gr_esfuerzo1", 0.22, 0.25]], "Ataque2": [["gr_esfuerzo1", 0.22, 0.25]], "Ataque3": [["gr_esfuerzo2", 0.22, 0.65], ["gr_toc", 0.325]], "Zarpazo1": [["gr_esfuerzo1", 0.10, 0.35]],
			"Impacto": [["gr_duele", 0.03, 0.2]], "Impacto_fuerte": [["gr_duele", 0.03, 0.7]], "Aturdido": [["gr_mareo", 0.30, 0.5]], "Cae": [["gr_cae", 0.50]], "Levanta": [["gr_levanta", 0.24]],
		},
		"clases": {
			"guardian": {
				"alto_casco": 1.80, "ancho": 2.12, "ocio": ["Se_sacude", "Juega", "Mariposa", "Se_estira"],
				"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Mandoble"], ["HombroD", "BrazoD", "AntebrazoD", "ManoD", "Escudo"]],
				"otras": {"Guardia": "Guardia_g", "Caminar": "Caminar_g", "Correr": "Correr_g", "Salto": "Salto_g", "Aire": "Aire_g", "Aterriza": "Aterriza_g", "Monta": "Monta_g", "Monta_corre": "Monta_corre_g",
					"Impacto": "Impacto_g", "Impacto_fuerte": "Impacto_fuerte_g", "Ataque1": "Ataque1_g", "Ataque2": "Ataque2_g", "Ataque3": "Ataque3_g"},
				"habilidades": {
					"estocada": "Estocada", "barrido": "Barrido", "lanzazo_largo": "Estocada", "lanza_arrojadiza": "Lanzar", "lanza_del_guardian": "Lanzar", "cubrir_aliado": "Cubrir",
					"muro_de_escudos": "Muro", "embate_de_escudo": "Embate", "fortin": "Fortin", "bandera_del_bando": "Bandera", "silbato": "Silbato", "persecucion": "Persecucion",
					"esposas": "Esposas", "redada": "Redada", "orden_de_arresto": "Arresto",
				},
				"estelas": {"Ataque1": [[0.24, 0.36]], "Ataque2": [[0.20, 0.42]], "Ataque3": [[0.24, 0.40]], "Estocada": [[0.12, 0.26]], "Barrido": [[0.12, 0.34]]},
				"con_efectos": ["Barrido", "Lanzar", "Embate", "Muro", "Cubrir", "Fortin", "Bandera", "Silbato", "Persecucion", "Redada"],
				"suena": {
					"Estocada": [["gr_esfuerzo1", 0.12]], "Barrido": [["gr_esfuerzo2", 0.12]], "Lanzar": [["gr_esfuerzo2", 0.12], ["gr_chasquea", 0.70]], "Embate": [["gr_esfuerzo2", 0.10], ["gr_tabla", 0.20]],
					"Muro": [["gr_planta", 0.18]], "Cubrir": [["gr_voy", 0.04], ["gr_tabla", 0.30]], "Fortin": [["gr_planta", 0.18], ["gr_vengan", 0.62]], "Bandera": [["gr_toc", 0.18], ["gr_vengan", 0.60]],
					"Silbato": [["gr_silbato", 0.15]], "Persecucion": [["gr_voy", 0.04], ["gr_tabla", 0.40]], "Esposas": [["gr_lazo", 0.10]], "Redada": [["gr_alto", 0.07]], "Arresto": [["gr_quieto", 0.10]],
					"Ataque1": [["gr_esfuerzo1", 0.24, 0.25]], "Ataque2": [["gr_esfuerzo1", 0.24, 0.25]], "Ataque3": [["gr_tabla", 0.19], ["gr_esfuerzo2", 0.28, 0.65]], "Aterriza": [["gr_planta", 0.09, 0.5]],
				},
			},
			"rastreador": {
				"alto_casco": 1.74, "ocio": ["Se_sacude", "Pato", "Juega", "Mariposa", "Se_estira"], "del_cinto": "Pato",
				"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Escopeta"]], "rodea": {"Escopeta": Vector3(-1.0, 0.10, 0.30)},
				"otras": {"Idle": "Idle_r", "Guardia": "Guardia_r", "Caminar": "Caminar_r", "Correr": "Correr_r", "Salto": "Salto_r", "Aire": "Aire_r", "Aterriza": "Aterriza_r", "Monta": "Monta_r",
					"Monta_corre": "Monta_corre_r", "Impacto": "Impacto_r", "Impacto_fuerte": "Impacto_fuerte_r", "Ataque1": "Ataque1_r", "Ataque2": "Ataque2_r", "Ataque3": "Ataque3_r"},
				# con las dos pistolas anda con las manos libres, y las saca para pelear
				"modos": {"": {"clips": ["Escopetazo", "Rafaga", "Doble", "Perforante", "Aliento"]}, "rifle": {"clips": ["Mira", "Supresion", "Culatazo", "Alto_calibre", "Tiro_cabeza", "Apunta"]}, "pistolas": {
					"clips": ["Rodilla", "Plomo", "Eagle", "Cegadora", "Danza"], "manos_libres": true,
					"cadenas": [["HombroD", "BrazoD", "AntebrazoD", "ManoD", "PistolaD"], ["HombroI", "BrazoI", "AntebrazoI", "ManoI", "PistolaI"]], "rodea": {}, "clavado": "enfundado",
					"otras": {"Idle": "Libre", "Guardia": "Guardia_p", "Caminar": "Caminar_libre", "Correr": "Correr_libre", "Impacto": "Impacto_p", "Impacto_fuerte": "Impacto_fuerte_p", "Ataque1": "Ataque1_p",
						"Ataque2": "Ataque2_p", "Ataque3": "Ataque3_p", "Salto": "Salto", "Aire": "Aire", "Aterriza": "Aterriza", "Monta": "Monta", "Monta_corre": "Monta_corre", "Herido": "Guardia_libre"}}},
				"habilidades": {
					"virote_certero": "Escopetazo", "rafaga": "Rafaga", "disparo_doble": "Doble", "virote_perforante": "Perforante", "disparo_de_caceria": "Aliento",
					"cepo": "Rodilla", "red": "Plomo", "boleadora": "Eagle", "trampa_de_humo": "Cegadora", "campo_minado": "Danza",
					"marcar_presa": "Mira", "aullido_de_caceria": "Supresion", "mordisco": "Culatazo", "persecucion_salvaje": "Alto_calibre", "jauria": "Tiro_cabeza",
				},
				"carga": {"jauria": "Apunta"},
				"estelas": {"Culatazo": [[0.12, 0.26]]},
				"con_efectos": ["Ataque1", "Ataque2", "Escopetazo", "Rafaga", "Doble", "Perforante", "Aliento", "Mira", "Supresion", "Alto_calibre", "Tiro_cabeza", "Rodilla", "Plomo", "Eagle", "Cegadora", "Danza", "Pato"],
				"suena": {
					"Pato": [["gr_busca", 0.30], ["gr_pato", 0.62], ["gr_cuac", 2.26], ["gr_cuac", 2.46], ["gr_tuyo", 2.72], ["gr_beso", 3.62], ["gr_busca", 4.22]],
					"Escopetazo": [["gr_bombea", 0.52]], "Rafaga": [["gr_bombea", 0.86]], "Doble": [["gr_bombea", 0.66]], "Perforante": [["gr_bombea", 0.58]], "Aliento": [["gr_uy", 0.36]],
					"Mira": [["gr_huele", 0.06], ["gr_ahi", 0.50]], "Culatazo": [["gr_esfuerzo2", 0.12]], "Supresion": [["gr_bombea", 0.56]], "Alto_calibre": [["gr_esfuerzo1", 0.24], ["gr_bombea", 0.70]], "Tiro_cabeza": [["gr_busco", 0.52]],
					"Rodilla": [["gr_gira_pistolas", 0.46]], "Eagle": [["gr_dientes", 0.03], ["gr_sopla", 0.88]], "Cegadora": [["gr_gira_pistolas", 0.60]], "Danza": [["gr_mareo", 2.02]], "Plomo": [["gr_dientes", 0.10], ["gr_sopla", 1.22]],
					"Ataque1": [], "Ataque2": [], "Ataque3": [],
				},
			},
		},
	},
	# La Golden Retriever hembra (herramientas/golden_retriever_hembra_juego.py): otro cuerpo, otra ropa y otras animaciones, con los mismos nombres y los mismos segundos en
	# lo que se comparte. De Chamán lleva un cayado con una campanita (el hueso Mandoble); de Guardiana, un girasol y un tutor de huerta; de Rastreadora, una regadera que dispara.
	"perro_golden_retriever_hembra": {
		"alto": 1.66, "alto_casco": 1.84, "ancho": 1.62, "ocio": ["Entierra", "Riega", "Abejorro", "Deshoja", "Charco", "Se_estira"], "del_cinto": "", "del_arma": "", "alas": 0.45, "piernas": [],
		"rodea": {"Mandoble": Vector3(-1.0, 0.10, 0.30)},
		"habilidades": {
			"totem_de_vida": "Totem", "toque_sanador": "Toque", "semilla_de_vida": "Semilla", "circulo_ancestral": "Circulo", "gran_espiritu": "Espiritu",
			"espiritu_del_rio": "Pez", "lluvia_sanadora": "Lluvia", "ola": "Marea", "torrente": "Torrente", "tormenta_del_espiritu": "Tormenta",
			"raices_atrapantes": "Raices", "piel_de_roble": "Roble", "espinas_del_bosque": "Espinas", "furia_del_roble": "Furia_roble", "bosque_vivo": "Bosque",
		},
		"carga": {"toque_sanador": "Canta"},
		"estelas": {"Ataque1": [[0.22, 0.36]], "Ataque2": [[0.19, 0.42]], "Ataque3": [[0.16, 0.36]], "Pez": [[0.12, 0.25]], "Marea": [[0.08, 0.28]], "Tormenta": [[0.14, 0.78]], "Furia_roble": [[0.49, 0.61]]},
		"con_efectos": ["Aterriza", "Ataque1", "Ataque2", "Ataque3", "Zarpazo1", "Zarpazo2", "Canta", "Totem", "Toque", "Semilla", "Circulo", "Espiritu", "Pez", "Lluvia", "Marea", "Torrente",
			"Tormenta", "Raices", "Roble", "Espinas", "Furia_roble", "Bosque", "Aturdido", "Cae", "Caido", "Levanta", "Victoria", "Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo",
			"Baile", "Entierra", "Riega", "Abejorro", "Deshoja", "Charco", "Se_estira", "Se_sienta", "Dormido", "Despierta"],
		"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Entierra", "Riega", "Abejorro", "Deshoja", "Charco", "Girasol", "Mapa", "Se_estira",
			"Dormido", "Se_duerme", "Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Herido", "Canta", "Toque", "Semilla", "Espiritu", "Lluvia", "Torrente", "Tormenta",
			"Raices", "Roble", "Furia_roble", "Bosque", "Silbato", "Esposas", "Redada", "Arresto", "Muro", "Cubrir", "Fortin", "Bandera", "Doble", "Apunta", "Mira", "Aliento", "Tiro_cabeza", "Rodilla", "Plomo",
			"Eagle", "Cegadora", "Danza"],
		# los hace herramientas/golden_retriever_hembra_sonidos.py
		"suena": {
			"Saludo": [["gh_hola", 0.20]], "Risa": [["gh_risa", 0.22]], "Enojo": [["gh_enojo", 0.34]], "Tristeza": [["gh_triste", 0.45]], "Sorpresa": [["gh_susto", 0.10]],
			"Carino": [["gh_carino", 0.36]], "Orgullo": [["gh_orgullo", 0.98]], "Victoria": [["gh_victoria", 0.42]], "Baile": [["gh_baile", 0.0]],
			"Entierra": [["gh_cava", 0.85], ["gh_sacude", 3.72], ["gh_duda", 4.50], ["gh_aja", 6.02]], "Riega": [["gh_riega", 0.62], ["gh_crece", 2.10]], "Abejorro": [["gh_zumba", 0.30], ["gh_achis", 2.06]],
			"Deshoja": [["gh_deshoja", 0.72], ["gh_quiere", 3.74]], "Charco": [["gh_charco", 2.09]], "Se_estira": [["gh_bostezo", 0.76]], "Se_sienta": [["gh_sienta", 0.74]], "Se_duerme": [["gh_bostezo", 0.38, 0.5]],
			"Dormido": [["gh_sueno", 0.10]], "Despierta": [["gh_despierta", 0.16]],
			"Canta": [["gh_canta", 0.0]], "Totem": [["gh_totem", 0.18]], "Toque": [["gh_sopla", 0.17]], "Semilla": [["gh_siembra", 0.10]], "Circulo": [["gh_campanadas", 0.18]], "Espiritu": [["gh_espiritu", 0.22]],
			"Pez": [["gh_salmon", 0.14]], "Lluvia": [["gh_lluvia", 0.14]], "Marea": [["gh_ola", 0.085]], "Torrente": [["gh_manguera", 0.18]], "Tormenta": [["gh_tormenta", 0.12]],
			"Raices": [["gh_raices", 0.12]], "Roble": [["gh_roble", 0.20]], "Espinas": [["gh_espinas", 0.08]], "Furia_roble": [["gh_mazo", 0.34]], "Bosque": [["gh_jardin", 0.18]],
			"Ataque1": [["gh_esfuerzo1", 0.22, 0.25]], "Ataque2": [["gh_esfuerzo1", 0.20, 0.25]], "Ataque3": [["gh_esfuerzo2", 0.20, 0.65], ["gh_campanazo", 0.325]], "Zarpazo1": [["gh_esfuerzo1", 0.10, 0.35]],
			"Zarpazo2": [["gh_esfuerzo1", 0.18, 0.35]], "Impacto": [["gh_duele", 0.03, 0.2]], "Impacto_fuerte": [["gh_duele", 0.03, 0.7]], "Aturdido": [["gh_mareo", 0.30, 0.5]], "Cae": [["gh_cae", 0.58]],
			"Levanta": [["gh_levanta", 0.24]],
		},
		"clases": {
			"guardian": {
				"alto_casco": 1.84, "ancho": 2.12, "ocio": ["Girasol", "Entierra", "Riega", "Abejorro", "Deshoja", "Se_estira"], "del_arma": "Girasol",
				"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Mandoble"], ["HombroD", "BrazoD", "AntebrazoD", "ManoD", "Escudo"]],
				"otras": {"Guardia": "Guardia_g", "Caminar": "Caminar_g", "Correr": "Correr_g", "Salto": "Salto_g", "Aire": "Aire_g", "Aterriza": "Aterriza_g", "Monta": "Monta_g", "Monta_corre": "Monta_corre_g",
					"Impacto": "Impacto_g", "Impacto_fuerte": "Impacto_fuerte_g", "Ataque1": "Ataque1_g", "Ataque2": "Ataque2_g", "Ataque3": "Ataque3_g"},
				"habilidades": {
					"estocada": "Estocada", "barrido": "Barrido", "lanzazo_largo": "Estocada", "lanza_arrojadiza": "Lanzar", "lanza_del_guardian": "Lanzar", "cubrir_aliado": "Cubrir",
					"muro_de_escudos": "Muro", "embate_de_escudo": "Embate", "fortin": "Fortin", "bandera_del_bando": "Bandera", "silbato": "Silbato", "persecucion": "Persecucion",
					"esposas": "Esposas", "redada": "Redada", "orden_de_arresto": "Arresto",
				},
				"estelas": {"Ataque1": [[0.22, 0.35]], "Ataque2": [[0.12, 0.40]], "Estocada": [[0.10, 0.24]], "Barrido": [[0.10, 0.32]], "Redada": [[0.08, 0.56]]},
				"con_efectos": ["Estocada", "Barrido", "Lanzar", "Embate", "Muro", "Cubrir", "Fortin", "Bandera", "Silbato", "Persecucion", "Esposas", "Redada", "Arresto"],
				"suena": {
					"Estocada": [["gh_esfuerzo1", 0.12]], "Barrido": [["gh_siega", 0.12]], "Lanzar": [["gh_esfuerzo2", 0.12], ["gh_chifla", 0.64]], "Embate": [["gh_pom", 0.20]],
					"Muro": [["gh_planta", 0.185], ["gh_asoma", 1.02]], "Cubrir": [["gh_sombrilla", 0.08]], "Fortin": [["gh_planta", 0.19], ["gh_taran", 0.40]], "Bandera": [["gh_planta", 0.185], ["gh_ronda", 0.30]],
					"Silbato": [["gh_chiflido", 0.145]], "Persecucion": [["gh_rueda", 0.06]], "Esposas": [["gh_cadena", 0.11]], "Redada": [["gh_raya", 0.08]], "Arresto": [["gh_sentado", 0.185]],
					"Ataque1": [["gh_esfuerzo1", 0.24, 0.25]], "Ataque2": [["gh_esfuerzo1", 0.22, 0.25]], "Ataque3": [["gh_esfuerzo2", 0.20, 0.65], ["gh_greda", 0.325]], "Aterriza": [["gh_greda", 0.09, 0.5]],
					"Girasol": [["gh_gira", 0.55], ["gh_gira", 2.68], ["gh_reta", 3.92], ["gh_gira", 4.24], ["gh_sol", 4.90]],
				},
			},
			"rastreador": {
				"alto_casco": 1.90, "ancho": 1.70, "ocio": ["Mapa", "Entierra", "Abejorro", "Deshoja", "Charco", "Se_estira"],
				"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Escopeta"]], "rodea": {"Escopeta": Vector3(-1.0, 0.10, 0.30)},
				"otras": {"Idle": "Idle_r", "Guardia": "Guardia_r", "Caminar": "Caminar_r", "Correr": "Correr_r", "Salto": "Salto_r", "Aire": "Aire_r", "Aterriza": "Aterriza_r", "Monta": "Monta_r",
					"Monta_corre": "Monta_corre_r", "Impacto": "Impacto_r", "Impacto_fuerte": "Impacto_fuerte_r", "Ataque1": "Ataque1_r", "Ataque2": "Ataque2_r", "Ataque3": "Ataque3_r"},
				# con las dos pistolas anda con las manos libres, y las saca para pelear
				"modos": {"": {"clips": ["Escopetazo", "Rafaga", "Doble", "Perforante", "Aliento"]}, "rifle": {"clips": ["Mira", "Supresion", "Culatazo", "Alto_calibre", "Tiro_cabeza", "Apunta"]}, "pistolas": {
					"clips": ["Rodilla", "Plomo", "Eagle", "Cegadora", "Danza"], "manos_libres": true,
					"cadenas": [["HombroD", "BrazoD", "AntebrazoD", "ManoD", "PistolaD"], ["HombroI", "BrazoI", "AntebrazoI", "ManoI", "PistolaI"]], "rodea": {}, "clavado": "enfundado",
					"otras": {"Idle": "Libre", "Guardia": "Guardia_p", "Caminar": "Caminar_libre", "Correr": "Correr_libre", "Impacto": "Impacto_p", "Impacto_fuerte": "Impacto_fuerte_p", "Ataque1": "Ataque1_p",
						"Ataque2": "Ataque2_p", "Ataque3": "Ataque3_p", "Salto": "Salto", "Aire": "Aire", "Aterriza": "Aterriza", "Monta": "Monta", "Monta_corre": "Monta_corre", "Herido": "Guardia_libre"}}},
				"habilidades": {
					"virote_certero": "Escopetazo", "rafaga": "Rafaga", "disparo_doble": "Doble", "virote_perforante": "Perforante", "disparo_de_caceria": "Aliento",
					"cepo": "Rodilla", "red": "Plomo", "boleadora": "Eagle", "trampa_de_humo": "Cegadora", "campo_minado": "Danza",
					"marcar_presa": "Mira", "aullido_de_caceria": "Supresion", "mordisco": "Culatazo", "persecucion_salvaje": "Alto_calibre", "jauria": "Tiro_cabeza",
				},
				"carga": {"jauria": "Apunta"},
				"estelas": {"Culatazo": [[0.12, 0.26]]},
				"con_efectos": ["Escopetazo", "Rafaga", "Doble", "Perforante", "Aliento", "Mira", "Supresion", "Culatazo", "Alto_calibre", "Tiro_cabeza", "Rodilla", "Plomo", "Eagle", "Cegadora", "Danza", "Mapa"],
				"suena": {
					"Mapa": [["gh_mapa", 0.42], ["gh_duda", 1.10], ["gh_mapa", 1.72], ["gh_duda", 2.70], ["gh_aja", 4.40]],
					"Escopetazo": [["gh_recarga", 0.42]], "Rafaga": [["gh_recarga", 0.74]], "Doble": [["gh_porrazo", 0.36]], "Perforante": [["gh_recarga", 0.46]], "Aliento": [["gh_pica", 0.36]],
					"Mira": [["gh_va", 0.12], ["gh_ahi", 0.50]], "Culatazo": [["gh_esfuerzo2", 0.10], ["gh_tong", 0.20]], "Supresion": [["gh_recarga", 0.50]], "Alto_calibre": [["gh_esfuerzo1", 0.22], ["gh_recarga", 0.62]],
					"Tiro_cabeza": [["gh_sopla_cano", 0.52]], "Rodilla": [["gh_silbando", 0.10], ["gh_gira_rociador", 0.46]], "Eagle": [["gh_ojos", 0.03], ["gh_quedo", 0.88]], "Cegadora": [["gh_gira_rociador", 0.62]],
					"Danza": [["gh_zapateo", 0.0]], "Plomo": [["gh_lalala", 0.12]], "Ataque1": [], "Ataque2": [], "Ataque3": [],
				},
			},
		},
	},
	# El Husky siberiano (herramientas/husky_siberiano_juego.py): Ninja, Brujo o Berserker. De Ninja lleva un ninjatō (el hueso Mandoble; la vaina, a la espalda), los copos que se saca de la
	# manga (Lanza1 y Lanza2, si el otro está lejos) y a Don Tronco; de Brujo, un báculo hecho con un patín del trineo; de Berserker, los dos frenos, uno en cada mano (Mandoble y Hacha2).
	# Lo que dibujan sus habilidades está en juego3d/habilidades/recetas_husky.gd y recetas_husky_clases.gd. Los gestos de siempre los comparten las tres clases: de los que cambian solo por
	# dónde queda el arma, el archivo de la clase trae nada más que esos huesos (datos.json, «solo_arma»).
	"perro_husky_siberiano": {
		"alto": 1.714, "alto_casco": 1.76, "ancho": 1.62, "ocio": ["Secreto", "Aulla", "Huellas", "Don_tronco", "Se_estira"], "del_cinto": "", "del_arma": "Don_tronco", "alas": 0.45, "piernas": [],
		"rodea": {"Mandoble": Vector3(-1.0, 0.10, 0.30)}, "lanza": ["Lanza1", "Lanza2"], "espalda": {"Tronco": 0.0, "CuerdaT": 0.0, "Vaina": 0.10}, "izquierda": {"mano": "D", "guarda": ["Shuriken"]},
		"entero": ["Relampago", "Kawarimi_sale", "Mil_estrellas", "Iaido", "Iaido_contra", "Salto_furioso", "Imparable", "Frenesi"],
		"habilidades": {
			"abanico_de_shuriken": "Abanico", "bomba_de_sapo": "Bomba_sapo", "dardo_de_sapo": "Dardo", "niebla_toxica": "Niebla", "lluvia_de_mil_estrellas": "Mil_estrellas",
			"corte_relampago": "Relampago", "iaido": "Iaido", "corte_rapido": "Corte_rapido", "tajo_del_viento_norte": "Viento_norte", "danza_de_la_luna": "Danza_luna",
			"kawarimi": "Kawarimi", "kunai_con_cuerda": "Kunai", "humo_ninja": "Humo", "clones_de_sombra": "Clones", "pacto_sombra": "Pacto",
		},
		"estelas": {"Ataque1": [[0.24, 0.39]], "Ataque2": [[0.22, 0.40]], "Ataque3": [[0.20, 0.39]], "Relampago": [[0.07, 0.30]], "Iaido": [[0.93, 1.07]], "Iaido_contra": [[0.02, 0.14]],
			"Corte_rapido": [[0.13, 0.27], [0.29, 0.42]], "Viento_norte": [[0.13, 0.29]],
			"Danza_luna": [[0.13, 0.27], [0.46, 0.60], [0.79, 0.93], [1.12, 1.26], [1.45, 1.59], [1.78, 1.94]]},
		"con_efectos": ["Aterriza", "Ataque1", "Ataque2", "Ataque3", "Lanza1", "Lanza2", "Zarpazo1", "Zarpazo2", "Abanico", "Bomba_sapo", "Dardo", "Niebla", "Mil_estrellas", "Relampago", "Iaido",
			"Iaido_contra", "Corte_rapido", "Viento_norte", "Danza_luna", "Kawarimi", "Kawarimi_sale", "Kunai", "Humo", "Clones", "Pacto", "Impacto_fuerte", "Aturdido", "Cae", "Caido", "Levanta", "Victoria",
			"Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Secreto", "Aulla", "Huellas", "Don_tronco", "Se_sienta", "Dormido", "Despierta"],
		"con_cara": ["Risa", "Enojo", "Tristeza", "Sorpresa", "Carino", "Orgullo", "Baile", "Saludo", "Victoria", "Secreto", "Aulla", "Huellas", "Don_tronco", "Cuenta_secretos", "Cuaderno_g", "Su_cola",
			"Lame_hielo", "Se_estira", "Dormido", "Se_duerme", "Despierta", "Aturdido", "Cae", "Caido", "Levanta", "Impacto", "Impacto_fuerte", "Herido", "Niebla", "Mil_estrellas", "Iaido", "Danza_luna",
			"Kawarimi", "Kawarimi_sale", "Humo", "Clones", "Pacto", "Canta", "Eclipse", "Mirada", "Mal_ojo", "Vacio", "Plaga", "Ancestral", "Hueso", "Aullido", "Manada", "Torbellino", "Voladora", "Ejecutar",
			"Rabia", "Cabezazo", "Frenesi", "Grunido", "Segundo_aire", "Reto", "Hierro", "Imparable"],
		# los hace herramientas/husky_siberiano_sonidos.py
		"suena": {
			"Saludo": [["hs_hola", 0.20]], "Risa": [["hs_risa", 0.20]], "Enojo": [["hs_enojo", 0.14]], "Tristeza": [["hs_triste", 0.40]], "Sorpresa": [["hs_susto", 0.06]],
			"Carino": [["hs_carino", 0.30]], "Orgullo": [["hs_orgullo", 0.30]], "Victoria": [["hs_victoria", 0.24]], "Baile": [["hs_baile", 0.0]],
			"Secreto": [["hs_sabe_algo", 0.40]], "Aulla": [["hs_aulla", 0.68]], "Huellas": [["hs_huellas", 0.34], ["hs_barre", 1.02], ["hs_silbando", 3.14]],
			"Don_tronco": [["hs_tronco_pone", 0.40], ["hs_tronco_oye", 0.98], ["hs_tronco_no", 2.62], ["hs_tronco_ya", 3.72], ["hs_tronco_pone", 4.88]],
			"Se_estira": [["hs_bostezo", 0.90]], "Se_sienta": [["hs_sienta", 0.50]], "Se_duerme": [["hs_bostezo", 0.24, 0.5]], "Dormido": [["hs_sueno", 0.10]], "Despierta": [["hs_despierta", 0.22]],
			"Ataque1": [["hs_tajo", 0.24], ["hs_esfuerzo1", 0.22, 0.25]], "Ataque2": [["hs_tajo", 0.22], ["hs_esfuerzo1", 0.20, 0.25]], "Ataque3": [["hs_tajo_hondo", 0.16], ["hs_esfuerzo2", 0.18, 0.65]],
			"Lanza1": [["hs_copo", 0.29], ["hs_esfuerzo1", 0.22, 0.2]], "Lanza2": [["hs_copo", 0.29], ["hs_esfuerzo1", 0.22, 0.2]], "Zarpazo1": [["hs_escarba", 0.11]], "Zarpazo2": [["hs_patada", 0.16]],
			"Abanico": [["hs_abanico", 0.06]], "Bomba_sapo": [["hs_sapo", 0.10]], "Dardo": [["hs_escupe", 0.10]], "Niebla": [["hs_agita", 0.03]], "Mil_estrellas": [["hs_mil", 0.16]],
			"Relampago": [["hs_relampago", 0.06]], "Iaido": [["hs_escucha", 0.12]], "Iaido_contra": [["hs_iaido", 0.0]], "Corte_rapido": [["hs_cruz", 0.10]], "Viento_norte": [["hs_viento_norte", 0.12]],
			"Danza_luna": [["hs_danza", 0.12]], "Kawarimi": [["hs_le_explica", 0.24]], "Kawarimi_sale": [["hs_no_estaba", 0.0]], "Kunai": [["hs_kunai", 0.10]], "Humo": [["hs_humo", 0.18]],
			"Clones": [["hs_clones", 0.12]], "Pacto": [["hs_pacto", 0.18]],
			"Impacto": [["hs_duele", 0.03, 0.2]], "Impacto_fuerte": [["hs_duele", 0.03, 0.7]], "Aturdido": [["hs_mareo", 0.10, 0.5]], "Cae": [["hs_cae", 0.10]], "Levanta": [["hs_levanta", 0.24]],
			"Herido": [["hs_uf", 0.30, 0.35]],
		},
		"clases": {
			"brujo": {
				"alto_casco": 1.96, "ancho": 1.90, "ocio": ["Cuenta_secretos", "Cuaderno_g", "Secreto", "Aulla", "Huellas", "Se_estira"], "del_arma": "Cuenta_secretos", "espalda": {}, "izquierda": {"mano": "D"},
				"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Mandoble"]], "ap": "_b",
				"otras": {"Idle": "Idle_b", "Guardia": "Guardia_b", "Caminar": "Caminar_b", "Correr": "Correr_b", "Salto": "Salto_b", "Aire": "Aire_b", "Aterriza": "Aterriza_b", "Monta": "Monta_b",
					"Monta_corre": "Monta_corre_b", "Impacto": "Impacto_b", "Impacto_fuerte": "Impacto_fuerte_b", "Ataque1": "Ataque1_b", "Ataque2": "Ataque2_b", "Ataque3": "Ataque3_b"},
				"habilidades": {
					"orbe_sombrio": "Orbe", "garras_del_abismo": "Garras", "rayo_oscuro": "Rayo", "vacio": "Vacio", "eclipse": "Eclipse", "maldicion_de_pulgas": "Pulgas", "mirada_de_piedra": "Mirada",
					"mal_de_ojo": "Mal_ojo", "plaga": "Plaga", "maldicion_ancestral": "Ancestral", "hueso_fantasma": "Hueso", "sello_de_piedra": "Sello", "espiritu_guardian": "Guardian",
					"aullido_fantasma": "Aullido", "manada_espectral": "Manada",
				},
				"carga": {"orbe_sombrio": "Canta", "garras_del_abismo": "Canta", "rayo_oscuro": "Canta", "vacio": "Canta", "eclipse": "Canta", "mirada_de_piedra": "Canta", "mal_de_ojo": "Canta",
					"plaga": "Canta", "maldicion_ancestral": "Canta", "manada_espectral": "Canta"},
				"estelas": {"Ataque1": [[0.22, 0.38]], "Ataque2": [[0.22, 0.39]]},
				"con_efectos": ["Idle", "Guardia", "Canta", "Orbe", "Garras", "Rayo", "Vacio", "Eclipse", "Pulgas", "Mirada", "Mal_ojo", "Plaga", "Ancestral", "Hueso", "Sello", "Guardian", "Aullido", "Manada",
					"Cuenta_secretos", "Cuaderno_g"],
				"suena": {
					"Idle": [["hs_susurra", 1.34, 0.4]], "Ataque1": [["hs_varillazo", 0.24]], "Ataque2": [["hs_varillazo", 0.24]], "Ataque3": [["hs_baculazo", 0.32]], "Canta": [["hs_conjura", 0.0]],
					"Orbe": [["hs_orbe", 0.10]], "Garras": [["hs_garras", 0.14]], "Rayo": [["hs_rayo", 0.14]], "Vacio": [["hs_shh", 0.10]], "Eclipse": [["hs_eclipse", 0.20]], "Pulgas": [["hs_pulgas", 0.02]],
					"Mirada": [["hs_mirada", 0.22]], "Mal_ojo": [["hs_mal_ojo", 0.18]], "Plaga": [["hs_plaga", 0.18]], "Ancestral": [["hs_ancestral", 0.24]], "Hueso": [["hs_hueso", 0.10]],
					"Sello": [["hs_firma", 0.10]], "Guardian": [["hs_guardian", 0.10]], "Aullido": [["hs_aullido", 0.17]], "Manada": [["hs_manada", 0.17]],
					"Cuenta_secretos": [["hs_cuenta", 0.44], ["hs_pilla", 2.44]], "Cuaderno_g": [["hs_anota", 0.48], ["hs_llave", 1.72]],
				},
			},
			"berserker": {
				"alto_casco": 1.94, "ancho": 1.90, "ocio": ["Su_cola", "Lame_hielo", "Secreto", "Aulla", "Huellas", "Se_estira"], "del_arma": "Lame_hielo", "espalda": {}, "izquierda": {"mano": ""},
				"cadenas": [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Mandoble"], ["HombroD", "BrazoD", "AntebrazoD", "ManoD", "Hacha2"]], "ap": "_k",
				"rodea": {"Mandoble": Vector3(-1.0, 0.10, 0.30), "Hacha2": Vector3(1.0, 0.10, 0.30)},
				"otras": {"Idle": "Idle_k", "Guardia": "Guardia_k", "Caminar": "Caminar_k", "Correr": "Correr_k", "Salto": "Salto_k", "Aire": "Aire_k", "Aterriza": "Aterriza_k", "Monta": "Monta_k",
					"Monta_corre": "Monta_corre_k", "Impacto": "Impacto_k", "Impacto_fuerte": "Impacto_fuerte_k", "Ataque1": "Ataque1_k", "Ataque2": "Ataque2_k", "Ataque3": "Ataque3_k"},
				"habilidades": {
					"doble_hachazo": "Doble_hachazo", "torbellino_de_hachas": "Torbellino", "hachazo_de_lado": "De_lado", "hacha_voladora": "Voladora", "ejecutar": "Ejecutar", "rabia": "Rabia",
					"salto_furioso": "Salto_furioso", "cabezazo": "Cabezazo", "pisoton_furioso": "Pisoton", "frenesi": "Frenesi", "grunido": "Grunido", "segundo_aire": "Segundo_aire",
					"rugido_de_reto": "Reto", "aguante_de_hierro": "Hierro", "imparable": "Imparable",
				},
				# la estela de la segunda hacha lleva el nombre de su hueso
				"estelas": {"Ataque1": [[0.09, 0.21], [0.43, 0.56, "Hacha2"]], "Ataque2": [[0.09, 0.22, "Hacha2"], [0.43, 0.56]], "Ataque3": [[0.09, 0.20], [0.42, 0.52], [0.42, 0.52, "Hacha2"]],
					"Doble_hachazo": [[0.13, 0.28], [0.32, 0.48, "Hacha2"]], "Torbellino": [[0.12, 0.74], [0.12, 0.74, "Hacha2"]], "De_lado": [[0.13, 0.29], [0.13, 0.29, "Hacha2"]],
					"Ejecutar": [[0.39, 0.47], [0.39, 0.47, "Hacha2"]], "Salto_furioso": [[0.37, 0.47], [0.37, 0.47, "Hacha2"]]},
				"con_efectos": ["Doble_hachazo", "Torbellino", "De_lado", "Voladora", "Ejecutar", "Rabia", "Salto_furioso", "Cabezazo", "Pisoton", "Frenesi", "Grunido", "Segundo_aire", "Reto", "Hierro", "Imparable",
					"Su_cola", "Lame_hielo"],
				"suena": {
					"Ataque1": [["hs_hachazo1", 0.07], ["hs_hachazo2", 0.42], ["hs_esfuerzo1", 0.05, 0.25]], "Ataque2": [["hs_hachazo2", 0.07], ["hs_hachazo1", 0.42], ["hs_esfuerzo1", 0.40, 0.25]],
					"Ataque3": [["hs_hachazo1", 0.07], ["hs_frenazo", 0.43]],
					"Doble_hachazo": [["hs_doble", 0.15]], "Torbellino": [["hs_torbellino", 0.14]], "De_lado": [["hs_barrida", 0.13]], "Voladora": [["hs_voladora", 0.18]], "Ejecutar": [["hs_ejecuta", 0.16]],
					"Rabia": [["hs_rabia", 0.16]], "Salto_furioso": [["hs_salta", 0.09]], "Cabezazo": [["hs_clonc", 0.18]], "Pisoton": [["hs_pisoton", 0.18]], "Frenesi": [["hs_partida", 0.12]],
					"Grunido": [["hs_grunido", 0.14]], "Segundo_aire": [["hs_come_nieve", 0.22]], "Reto": [["hs_reto", 0.18]], "Hierro": [["hs_hierro", 0.14]], "Imparable": [["hs_toro", 0.20]],
					"Su_cola": [["hs_su_cola", 0.28]], "Lame_hielo": [["hs_lame", 1.16]],
				},
			},
		},
	},
}

# --- lo que le cuentan (contar_a) o deduce de los cuadros
var moviendo := false
var rapidez := 3.0                   # bloques por segundo
var suelo := true
var vy := 0.0
var ko := false
var vida := -1.0
var vida_max := 1.0
var golpes := 0                      # cuántos ataques básicos lleva: si sube, pega
var dur_ataque := 0.8
var montado := false
var de_lejos := false                 # este golpe básico lo tira (el Ninja: un shuriken) en vez de pegar con lo que lleva en la mano
var monta_corre := false
var asiento := Transform3D.IDENTITY
var preparando := false              # carga una habilidad o tensa: no se pone a hacer gracias
var control := false                 # una habilidad lo está moviendo
var estados: Node = null             # Estados.si_hay(quien)
var es_mio := false                  # el que maneja este jugador
var enemigo_cerca: Node3D = null     # a quién mira en la pelea

var cae_sola := true                 # estados.gd: se marea y se cae con sus propias animaciones (ni estrellitas ni tumbarlo)
var raza := ""                       # la de su carpeta: la hembra es <raza>_hembra
var porte := 1.0
var clase := ""                      # "" = la de siempre (Guerrero); si no, una de CLASES
var equipo := {}
var cara := {}
var con_arma := false

# lo de su cuerpo (PROPIO)
var _alto := ALTO
var _estelas: Dictionary = ESTELAS
var _con_efectos: Array = CON_EFECTOS
var _con_cara: Array = CON_CARA
var _clavado: Array = CLAVADO
var _huesos_piernas: Array = PIERNAS
var _suena: Dictionary = SUENA
var _gracias: Array = ["Se_lame", "Se_peina", "Se_estira", "Ovillo"]
var _del_cinto := "Ovillo"           # el ovillo lo lleva en el cinturón (si son varias, separadas por un espacio)
var _del_arma := ""                  # la gracia que hace con el arma (si son varias, separadas por un espacio)
var _del_pecho := ""                 # y la que necesita la armadura puesta (el horno del Rottweiler)
var _tira := false                   # su arma dispara: un arco
var _punos := false                  # su arma son las manos: no hay hoja ni punta
var _tajos := false                  # cada golpe dibuja sus propios tajos (recetas_negro.gd)
var _se_borra := false               # invisible, se deshace en un velo y le quedan los ojos (el gato negro)
var borrado := false                 # está invisible (contar_a). Solo cuenta para el que se borra así
var _velo := 0.0                     # cuánto lleva borrado: 0 entero, 1 solo el borde y los ojos
var _velo_espera := 0.0
static var _sh_velo: Shader = null
var tensando := -1.0                 # segundos que lleva tirando de la cuerda (Disparo cargado, mientras aprieta el botón); -1 = no
var _habilidades: Dictionary = HABILIDADES
var _cadenas: Array = [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Mandoble"]]      # del torso a cada cosa que lleva en las manos
var _alas := 1.0
var _lanza: Array = []               # las animaciones de cuando tira en vez de pegar (de_lejos)
var _entero: Array = []              # las que mueven el cuerpo entero: las piernas no corren por su cuenta
var _espalda := {}                   # lo que lleva a la espalda, si encima va una capa o una mochila: cuánto se corre para atrás (0 = no cabe: lo guarda)
var _izquierda := {}                 # el arma de la mano izquierda (accesorios.gd): en qué mano va de verdad ("" = no cabe) y qué guarda para tener esa mano libre
var _corridos := []
var _alto_casco := 0.0
var _carga: Dictionary = {}          # habilidad que se carga -> lo que hace mientras (en bucle, hasta que la suelta o se la cortan)
var _canta := ""
var _canta_hasta := 0.0
var _suya: Dictionary = {}           # su otra clase, si la raza trae sus propias animaciones para ella (PROPIO, "clases")
var _modo := ""                      # la forma del arma del Rastreador: "" escopeta, "pistolas" o "rifle"
var _de_siempre := {}                # clip -> lo que era en _info antes de cambiarlo por el de su clase
var _modos := {}                     # las formas de su arma (PROPIO, "modos", de su raza o de su otra clase): modo -> qué clips la traen y cuáles de los de siempre hace distinto
var _otro_modo := {}                 # las mallas de las armas que ahora no lleva en la mano
var _hoja: Dictionary = {}           # datos.json: el largo de lo que deja estela
var ancho := 0.0
var _mano := "I"                     # la mano de la que sale lo que lanza si no lleva arma
var _sale := {}                      # animación -> en qué segundo se suelta lo que lanza

var _quien: Node3D = null
var _cuadros: Array[Node3D] = []
var _raiz: Node3D
var _esq: Skeleton3D
var _ap: AnimationPlayer
var _ap2: AnimationPlayer            # las piernas, cuando pega o lanza algo mientras corre
var _info := {}                      # clip -> {anim, k, t}
var _d := {}                         # datos.json
var _mallas := [{}, {}, {}]          # por nivel: malla -> MeshInstance3D
var _ojo := {}                       # lo que su modelo de ojos hace distinto del de siempre: la opción que eligió en tonos.mirada (_acomodar_ojo)
var _apagadas := {}                  # mallas de rasgos que no eligió, pero que se dejan a mano para cambiarlas al vuelo (cara.probando: la pantalla de personalizar)
var _efectos: MeshInstance3D
var _furia: MeshInstance3D
var _mat_fuego: ShaderMaterial
var _mats: Array[ShaderMaterial] = []
var _con_pelo: Array[ShaderMaterial] = []      # los que se pintan con lo que eligió: el cuerpo y los pantalones (entre las grebas asoma pelo)
var _mat_arma: ShaderMaterial
var _de_magia := {}                  # datos.json, «tinta»: los huesos cuya escala dice cuánto se le encienden los dibujos de la piel, y de qué color (el Esfinge)
var _prende := Vector3.ZERO
var _luz: OmniLight3D
var _estela: MeshInstance3D
var _estela2: MeshInstance3D         # la del arma de la otra mano (los dos frenos del Husky Berserker)
var _h := {}                         # hueso -> número
var _calidad := 0
var _nivel := -1
var _tam := 1.0
var _se_ve := true
var _debe := 0.0
var _cuadro := 0

var _que := NADA
var _clip := ""                      # el que manda ahora
var _base := ""                      # quieto, corriendo... lo que haría si no hiciera otra cosa
var _t := 0.0
var _t0 := 0.0
var _fin := 0.0
var _ritmo := 1.0
var _sigue := ""                     # qué viene después del clip en curso (Cae -> Caido)
var _luego: Array[String] = []       # y después de eso (planta el mandoble, baila, lo recoge; o los golpes que faltan de una racha)
var _racha := 0.0                    # una racha: cuánto dura cada golpe
var _cargando := ""                  # el hechizo que está cargando: su animación espera en el segundo en que se lanza
var _espera_en := 0.0
var _espera_hasta := 0.0
var _al_tiro := 0.0                  # el mandoble vuelve a la mano sin mezcla: si no, cruza por el medio del cuerpo
var _al_total := 0.0
var _rodea := {}                     # el que lo lleva dando la vuelta por afuera en vez de aparecer: hueso -> hacia dónde
var _viene := []                     # y dónde tenía cada cosa cuando empezó, respecto del torso
var _apoya := {}                     # datos.json, clip -> [[segundo, mano izquierda, mano derecha]...]: cuánto la tiene apoyada en la puerta o en la maza plantadas
var _brazos := []                    # y los huesos de cada brazo, con su giro en Libre: así le quedan cuando no lleva ni una ni otra
var _arma_en := {}                   # clip -> [animación, [hueso, pista del giro, pista del lugar]...] del torso al mandoble
var _piernas := false
var _suelta_piernas := 0.0
var _color := Color(0.62, 0.86, 1.0)

var _reloj := 0.0
var _edad := 0.0
var _golpes_vistos := -1
var _pelea_hasta := -9.0
var _vida_antes := -1.0
var _vida_pelea := 1.0               # con cuánta vida empezó la última pelea (fracción)
var _vida_minima := 1.0              # y hasta dónde llegó
var _en_pelea_antes := false
var _ko_antes := false
var _aire := 0.0
var _en_aire := false
var _volando_de_un_golpe := false    # lo mandaron por el aire (estados.gd mueve el modelo)
var _quieto := 0.0
var _proxima := 6.0                  # cuándo le toca la próxima gracia
var _ultima := ""
var _modo_ocio := 0                  # 0 de pie, 1 sentado, 2 dormido
var _pendientes: Array = []          # emociones que esperan a que esté quieto: [clip, vence]
var _saludados := {}
var _t_social := 0.0
var _estatua := 0.0
var _flash := 0.0
var _sacudon := Vector3.ZERO
var _mirada := Vector2.ZERO
var _furia_hasta := -1.0
var _fuego := 0.0
var _animo_hasta := -1.0
var _animo := 0.0
var _calor := 0.0
var _nieve_hasta := -1.0             # Pelaje de nieve: se le junta en todo lo que mira para arriba (personaje.gdshader)
var _nieve_meta := 0.0
var _nieve_cae := Callable()        # avisa cuando un golpe le bota nieve (false) o se la bota toda (true)
var _nieve_queda := -1.0            # cuánto le quedaba al escudo en el cuadro anterior; -1 = todavía no lo tuvo
var _nevado := 0.0
var _u_paso := 0.0
var _pup := 0.0

## El porte de cada raza: cuántas veces el alto con que está modelada (1 = 1,88 bloques con las orejas). El Maine Coon es el más grande de todos los gatos (Rober,
## 25-dic-2026) y con esto mide 2,3. Los demás, cuando se rehagan, van todos por debajo de él, entre 1,85 y 2,0: ninguno queda más chico que hoy (1,7 a 1,8).
## Solo cambia cómo se ve: el choque, el alcance y el daño son los mismos para todas las razas.
static var portes := {"gato_maine_coon": 1.22, "gato_maine_coon_hembra": 1.134,      # ella, 2,2: más chica que él y más grande que las demás (wAr, 25-dic-2026)
		"gato_esfinge": 1.055, "gato_esfinge_hembra": 0.986,                          # 2,0 y 1,9
		"gato_mau_egipcio": 1.0975, "gato_mau_egipcio_hembra": 1.036,                 # él 1,95 y ella 1,85
		"gato_gato_negro": 1.069, "gato_gato_negro_hembra": 1.0084,                   # él 1,90 y ella 1,80
		"gato_gato_rubio": 1.0975, "gato_gato_rubio_hembra": 1.036,                   # él 1,95 y ella 1,85
		"gato_siames": 1.011, "gato_siames_hembra": 0.9545,                           # él 1,90 y ella 1,80
		"gato_angora": 0.9916, "gato_angora_hembra": 0.9404,                  # él 1,90 y ella 1,80
		"perro_labrador": 1.37, "perro_labrador_hembra": 1.1714,              # él 2,3 (macizo; el Husky sigue siendo el más alto) y ella 1,90
		"perro_beagle": 1.1308, "perro_beagle_hembra": 1.0763,                # él 1,85 y ella 1,75
		"perro_mastin_tibetano": 1.313,                                               # 2,3 con la melena, como el Maine Coon, y más ancho: es el perro más grande
		"perro_golden_retriever": 1.265, "perro_golden_retriever_hembra": 1.205,      # 2,1 y 2,0
		"perro_husky_siberiano": 1.4583,                                              # 2,5: grande y fuerte, el perro más alto; el Mastín sigue siendo el más ancho (wAr, 31-dic-2026)
		"perro_rottweiler": 1.39}                                                     # 2,2 hasta la coronilla (Rober, 31-dic-2026): más que el Golden y menos que el Mastín. Los cuernos del casco, aparte

static var _cache := {}              # raza -> {escena, datos, piernas}
static var _tonos := {}              # raza -> lo que se puede elegir: por cada rasgo, una lista de {n = nombre, c = colores, muestra, z = zonas, v = mallas}, según el rasgo

## Aprobado por Rober (25-dic-2026): salen con esqueleto las razas de RAZAS. En false, todas vuelven a sus cuadros de vóxeles (así se filma el «antes»).
static var activo := true
## Aprobado por wAr (25-dic-2026): las hembras de CON_HEMBRA salen con su esqueleto. En false, vuelven a sus cuadros de vóxeles.
static var hembras := true
## Las que ya tienen su modelo en el juego pero todavía nadie aprobó: siguen saliendo con sus cuadros de vóxeles. Para prender una, se saca de esta lista;
## para apagarla, se vuelve a poner. El Mastín tibetano y el Golden Retriever están aprobados y prendidos desde el 28-dic-2026.
## La Golden Retriever hembra, desde el 29-dic-2026. Una hembra se apaga con su nombre completo («perro_golden_retriever_hembra») y él sigue prendido.
## Razas que no se muestran en el juego todavía. El Rottweiler ya está encendido (Rober, 1-ene-2027).
static var apagadas := []


static func tiene(r: String, sexo := "macho") -> bool:
	if sexo == "hembra" and not (hembras and r in CON_HEMBRA):
		return false
	return activo and r in RAZAS and not r in apagadas and not cual(r, sexo) in apagadas and ResourceLoader.exists(CARPETA % cual(r, sexo) + "modelo.glb")


## Lo que cambia con esa clase en una raza que trae sus propias animaciones para ella ({} si no: es la de siempre, o una de CLASES).
static func de_su_clase(r: String, clase_: String) -> Dictionary:
	return PROPIO.get(r, {}).get("clases", {}).get(clase_, {})


## ¿Tiene su propio retrato, vestido de esa clase?
static func con_retrato(r: String, clase_: String) -> bool:
	return CLASES.has(clase_) and clase_ != Clases.de_siempre(r.trim_suffix("_hembra")) or not de_su_clase(r, clase_).is_empty()


## Su carpeta y su nombre en PROPIO y portes.
static func cual(r: String, sexo := "macho") -> String:
	return r + "_hembra" if sexo == "hembra" else r


## Lo que se puede elegir de esta raza ({} si todavía no se puede). Ver RASGOS.
static func tonos(r: String, sexo := "macho") -> Dictionary:
	return _de_elegir(cual(r, sexo)) if tiene(r, sexo) else {}


static func _de_elegir(q: String) -> Dictionary:           # q: su carpeta. La que no trae nada para elegir (sin «tonos» en datos.json), {}; ella, solo los ojos
	if not _tonos.has(q):
		var d = JSON.parse_string(FileAccess.get_file_as_string(CARPETA % q + "datos.json"))
		_tonos[q] = d.get("tonos", {}) if d is Dictionary else {}
	return _tonos[q]


## Lo arma como hijo de `padre` y devuelve los cinco cuadros vacíos que espera el resto del juego.
## modo: con qué forma del arma parte (Rastreador: "" escopeta, "pistolas", "rifle"); después se cambia con poner_modo.
static func montar(r: String, padre: Node3D, eq: Dictionary, c: Dictionary, sexo := "macho", clase_ := "", modo := "") -> Array[Node3D]:
	if clase_ == Clases.de_siempre(r):                     # la de siempre de su raza, dicha por su nombre (el Bobtail, «samurai», que también es una de CLASES)
		clase_ = ""
	var v := new()
	v.name = "Vivo"
	v._suya = de_su_clase(cual(r, sexo), clase_)
	v.clase = clase_ if CLASES.has(clase_) or not v._suya.is_empty() else ""
	v._modo = modo
	v._armar(cual(r, sexo), eq, c)
	padre.add_child(v)
	var lista: Array[Node3D] = []
	for i in 5:
		var n := Node3D.new()
		n.name = "Cuadro%d" % i
		n.visible = i == 0
		n.set_meta("vivo", v)
		padre.add_child(n)
		lista.append(n)
	lista[0].tree_exiting.connect(v._se_van_los_cuadros)
	v._cuadros = lista
	return lista


## El personaje vivo de una lista de modelos (null si es de los de vóxeles).
static func de(lista: Array) -> Node3D:
	if lista.is_empty() or not is_instance_valid(lista[0]) or not (lista[0] as Node).has_meta("vivo"):
		return null
	var v = (lista[0] as Node).get_meta("vivo")
	return v if is_instance_valid(v) else null


func _se_van_los_cuadros() -> void:
	if _cuadros.is_empty() or _cuadros[0].is_queued_for_deletion():      # vacía: quien los pidió ya los soltó
		queue_free()


## Quién lo maneja: tiene que tener contar_a(vivo).
func poner_quien(q: Node3D) -> void:
	_quien = q
	if _d.has("tinta"):
		Hechizos.adelanta()                                # lo que dibuja su magia, en otro hilo: el primero no traba el juego
	elif raza.begins_with("gato_angora") and clase == "":
		Milagros.adelanta(raza.ends_with("_hembra"))
	elif raza == "perro_labrador_hembra" and clase == "":
		Maleficios.adelanta(true)
	elif raza.begins_with("perro_beagle") and clase == "":
		Cacerias.adelanta(raza.ends_with("_hembra"))
	_golpes_vistos = -1
	q.contar_a(self)
	_vida_antes = vida
	_ko_antes = ko
	if ko:
		_tocar("Caido", 0.0)
		_que = CAIDO


# ------------------------------------------------------------------ armarlo

## Lo que cambia de un cuerpo a otro, o de una clase a otra. Los efectos y los sonidos de su clase se suman a los de siempre.
func _poner_lo_suyo(de_aca: Dictionary) -> void:
	_alto = de_aca.get("alto", _alto)
	_estelas = de_aca.get("estelas", _estelas)
	var suma := is_same(de_aca, _suya)
	_con_efectos = _con_efectos + de_aca.get("con_efectos", []) if suma else de_aca.get("con_efectos", _con_efectos)
	_con_cara = de_aca.get("con_cara", _con_cara)
	_clavado = de_aca.get("clavado", _clavado)
	_huesos_piernas = de_aca.get("piernas", _huesos_piernas)
	_suena = _suena.merged(de_aca.get("suena", {}), true) if suma else de_aca.get("suena", _suena)
	_gracias = de_aca.get("ocio", _gracias)
	_del_cinto = de_aca.get("del_cinto", _del_cinto)
	_del_arma = de_aca.get("del_arma", _del_arma)
	_del_pecho = de_aca.get("del_pecho", _del_pecho)
	_habilidades = de_aca.get("habilidades", _habilidades)
	_carga = de_aca.get("carga", _carga)
	_cadenas = de_aca.get("cadenas", _cadenas)
	_rodea = de_aca.get("rodea", _rodea)
	_alas = de_aca.get("alas", _alas)
	_lanza = de_aca.get("lanza", _lanza)
	_entero = de_aca.get("entero", _entero)
	_espalda = de_aca.get("espalda", _espalda)
	_izquierda = de_aca.get("izquierda", _izquierda)
	_modos = de_aca.get("modos", {})


func _armar(r: String, eq: Dictionary, c: Dictionary) -> void:
	raza = r
	var suyo: Dictionary = PROPIO.get(r, {})
	_poner_lo_suyo(suyo)
	if not _suya.is_empty():
		_poner_lo_suyo(_suya)
	_tira = suyo.get("tira", false)
	_tajos = suyo.get("tajos", false)
	_punos = _suya.get("punos", suyo.get("punos", false) and _suya.is_empty())
	_se_borra = suyo.get("se_borra", false)
	_alto_casco = _suya.get("alto_casco", suyo.get("alto_casco", 0.0)) if eq.has("casco") else 0.0
	ancho = _suya.get("ancho", suyo.get("ancho", 0.0)) if eq.has("arma") else 0.0
	_mano = suyo.get("mano", _mano)
	_sale = suyo.get("sale", _sale)
	equipo = eq.duplicate()
	cara = c.duplicate()
	con_arma = (_punos and _suya.is_empty()) or equipo.has("arma") and (not _suya.is_empty() or bool(CLASES.get(clase, {}).get("armado", true)))
	if not _cache.has(r):
		var txt := FileAccess.get_file_as_string(CARPETA % r + "datos.json")
		_cache[r] = {"escena": load(CARPETA % r + "modelo.glb"), "datos": JSON.parse_string(txt), "piernas": AnimationLibrary.new()}
	var g: Dictionary = _cache[r]
	_d = g["datos"]
	if not _suya.is_empty() and FileAccess.file_exists(CARPETA % r + clase + ".json"):      # lo de datos.json que en su otra clase es distinto
		if not g.has("datos_" + clase):
			g["datos_" + clase] = _d.merged(JSON.parse_string(FileAccess.get_file_as_string(CARPETA % r + clase + ".json")), true)
		_d = g["datos_" + clase]
	_apoya = _d.get("apoya", {})
	_clavado = _d.get("clavado", _clavado)
	_hoja = _d.get("hojas", {}).get(clase, _d.get("hoja", {}))
	_suena = _d.get("suena", _suena)                       # las razas nuevas traen esto en su propio archivo
	_con_efectos = _d.get("con_efectos", _con_efectos)
	_de_magia = _d.get("tinta", _d.get("brasas", {}))
	_raiz = (g["escena"] as PackedScene).instantiate()
	porte = float(portes.get(r, 1.0))
	_raiz.scale = Vector3.ONE * porte
	add_child(_raiz)
	_esq = _raiz.find_children("*", "Skeleton3D", true, false)[0]
	_ap = _raiz.find_child("AnimationPlayer", true, false)
	_ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_ap2 = AnimationPlayer.new()
	_ap2.name = "Piernas"
	_ap2.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_ap.get_parent().add_child(_ap2)
	_ap2.root_node = _ap2.get_path_to(_ap.get_node(_ap.root_node))
	_ap2.add_animation_library("", g["piernas"])
	if not _suya.is_empty():
		_sumar_clips(clase)
	for n in _ap.get_animation_list():
		var s := String(n)
		var x2 := s.ends_with("_x2")
		_info[s.trim_suffix("_x2")] = {"anim": s, "k": 2.0 if x2 else 1.0, "t": _ap.get_animation(n).length / (2.0 if x2 else 1.0)}
	if _punos and _suya.is_empty():                          # con los puños puestos o sin ellos se para, camina y pega igual
		for q in [["Caminar_libre", "Caminar"], ["Correr_libre", "Correr"], ["Zarpazo1", "Ataque1"], ["Zarpazo2", "Ataque2"]]:
			_info[q[0]] = _info[q[1]]
	for n in ["Cadera", "Torso", "Cuello", "Cabeza", "Mandoble", "ManoD", "ManoI", "ParpadoD", "ParpadoI", "ParpadoBD", "ParpadoBI", "PupilaD", "PupilaI", "PupilaGD", "PupilaGI", "ComisuraD", "ComisuraI",
			"ColmilloD", "ColmilloI", "Mandibula", "Lengua0", "Lengua1", "CejaD", "CejaI", "AlaD", "AlaI", "AlaPD", "AlaPI"] + _de_magia.keys():
		_h[n] = _esq.find_bone(n)
	if _huesos_piernas.is_empty():
		_huesos_piernas = _de_la_cintura_abajo()
	_vestir()
	preload("res://juego3d/jugador/accesorios.gd").vestir(_esq, equipo, _d.get("palma", {}), raza, _izquierda.get("mano", "I"))
	if equipo.has("arma_izquierda"):
		for h: String in _izquierda.get("guarda", []):
			_corridos.append([_esq.find_bone(h), 0.0])
	if equipo.has("capa") or equipo.has("mochila"):
		for h: String in _espalda:
			_corridos.append([_esq.find_bone(h), 0.0 if equipo.has("mochila") else float(_espalda[h])])
	_estela = Estela.new()
	add_child(_estela)
	if not _suya.is_empty() or not _modos.is_empty():
		_de_siempre = _info.duplicate()
		_cambiar_clips()


## Las animaciones de su otra clase, del archivo donde está su ropa. Se suman una sola vez: todos los de su raza comparten la misma lista.
func _sumar_clips(archivo: String) -> void:
	var lib: AnimationLibrary = _ap.get_animation_library("")
	if lib.has_meta(archivo):
		return
	lib.set_meta(archivo, true)
	var e := (load(CARPETA % raza + archivo + ".glb") as PackedScene).instantiate()
	var de: AnimationPlayer = e.find_child("AnimationPlayer", true, false)
	for n in de.get_animation_list():
		if not lib.has_animation(n):
			lib.add_animation(n, de.get_animation(n))
	e.free()
	# los gestos que en su otra clase cambian solo por dónde queda el arma: el de siempre, con esos huesos en su lugar
	var ap := str(_suya.get("ap", ""))
	for n: String in _d.get("solo_arma", {}).get(archivo, []):
		var a: Animation = lib.get_animation(n if lib.has_animation(n) else n + "_x2").duplicate(true)
		var solo: Animation = lib.get_animation(n + ap if lib.has_animation(n + ap) else n + ap + "_x2")
		var x2 := lib.has_animation(n + "_x2")
		for i in solo.get_track_count():
			var ya := a.find_track(solo.track_get_path(i), solo.track_get_type(i))
			if ya >= 0:
				a.remove_track(ya)
			solo.copy_track(i, a)
		for q: String in [n + ap, n + ap + "_x2"]:
			if lib.has_animation(q):
				lib.remove_animation(q)
		lib.add_animation(n + ap + ("_x2" if x2 else ""), a)


## Su clase (y, si su arma cambia de forma, el modo en que está) hace a su manera lo de siempre: caminar, estar en guardia, recibir un golpe...
func _cambiar_clips() -> void:
	var m: Dictionary = _modos.get(_modo, {})
	var otras: Dictionary = _suya.get("otras", _d.get("otras", {})).merged(m.get("otras", {}), true)
	for c: String in _d.get("solo_arma", {}).get(clase, []):
		otras[c] = c + str(_suya.get("ap", ""))
	_info.merge(_de_siempre, true)
	for c: String in otras:
		if (con_arma or _suya.get("siempre", false)) and _de_siempre.has(otras[c]):
			_info[c] = _de_siempre[otras[c]]
	_cadenas = m.get("cadenas", _suya.get("cadenas", _cadenas))
	_rodea = m.get("rodea", _suya.get("rodea", _rodea))
	var fijas: Array = _d.get(m.get("clavado", "clavado"), _clavado)
	_clavado = fijas.filter(func(c: String) -> bool: return not otras.has(c)) + otras.keys().filter(func(c: String) -> bool: return otras[c] in fijas)
	if _suya.is_empty():                                   # las de su raza vuelven a ser las de siempre al soltar las pistolas
		_cadenas = m.get("cadenas", PROPIO[raza].get("cadenas", [["HombroI", "BrazoI", "AntebrazoI", "ManoI", "Mandoble"]]))
	_arma_en.clear()
	_ver_arma()


## De las armas que cambian de forma, cuál se ve: la del modo en que está o, en los gestos que dice su «junta», la de siempre. Devuelve si cambió.
func _ver_arma() -> bool:
	if _modos.is_empty():
		_otro_modo = {}
		return false
	var modo := "" if _clip in _modos.get(_modo, {}).get("junta", []) else _modo
	var es := "arma" + ("_" + clase if clase != "" else "") + ("_" + modo if modo != "" else "")
	var antes := _otro_modo
	_otro_modo = {}
	for k: String in _mallas[0]:
		if (k == "arma" or k.begins_with("arma_")) and k.trim_suffix("_epico") != es:
			_otro_modo[k] = true
	return _otro_modo != antes


## La forma del arma que cambia de forma (el Rastreador: jugador3d.modo_arma). El cambio se ve al tiro, sin armarlo de nuevo.
func poner_modo(m: String) -> void:
	if m == _modo or (_suya.is_empty() and _modos.is_empty()):
		return
	_modo = m
	_cambiar_clips()
	if _nivel >= 0:
		_mostrar()
	if _que == NADA and is_inside_tree():
		_base = ""
		_elegir_base(0.18)
	elif _piernas:
		_base = ""


## Una habilidad del Rastreador trae su arma: la cambia ahí mismo, aunque a esta pantalla todavía no le hayan avisado.
func _modo_de(clip: String) -> void:
	for m: String in _modos:
		if clip in _modos[m].get("clips", []):
			poner_modo(m)


## ¿Lo que tiene en la mano no se apoya en el suelo? Las pistolas van en su funda: donde los otros se afirman en el bastón, no hay nada.
func _sin_apoyo() -> bool:
	return not con_arma or bool(_modos.get(_modo, {}).get("manos_libres", false))


## Las piernas del que no trae la lista escrita: la raíz y todo lo que cuelga de la cadera, menos el torso.
func _de_la_cintura_abajo() -> Array:
	var out := [_esq.get_bone_name(_esq.get_bone_parent(_h["Cadera"]))] if _esq.get_bone_parent(_h["Cadera"]) >= 0 else []
	var van := [_h["Cadera"]]
	while not van.is_empty():
		var h: int = van.pop_back()
		out.append(_esq.get_bone_name(h))
		for i in _esq.get_bone_children(h):
			if i != int(_h["Torso"]):
				van.append(i)
	return out


func _vestir() -> void:
	var usa := {"cuerpo": -1}                               # malla -> rareza (-1 = el cuerpo)
	var suya: Dictionary = CLASES.get(clase, {}) if _suya.is_empty() else {}
	for s in RANURAS:
		if equipo.has(s) and not _suya.is_empty():
			var q: int = RAREZA.get(str(equipo[s]), 0)
			var mia := "%s_%s" % [s, clase]
			usa["con_" + mia] = -1                          # el pelo que esa prenda deja a la vista y la de la clase de siempre no
			for m: String in _suya.get("modos", {"": {}}) if s == "arma" else {"": {}}:
				var k := mia + ("_" + m if m != "" else "")
				usa[k] = q
				if q == 2 and s == "arma":
					usa[k + "_epico"] = -1
			if q >= 2 and s != "arma":
				usa["%s_%s" % [mia, "epico" if q == 2 else "legendario"]] = -1
		elif equipo.has(s):
			var q: int = RAREZA.get(str(equipo[s]), 0)
			var otra := str(suya.get("cambia", {}).get(s, ""))
			usa[s if otra == "" else otra] = q
			if q < 3:
				usa[s + "_comun"] = q                       # lo que en el legendario es otra cosa (el cuerno quebrado del Rottweiler)
			usa["con_" + s] = -1                            # el pelo que en vez de sacarse se aplasta debajo de esa prenda (el Mau egipcio)
			for m: String in _modos if s == "arma" else {}:      # las otras formas de su arma
				if m != "":
					usa["arma_" + m] = q
			if suya.get("suma", {}).has(s):
				usa[suya["suma"][s]] = q
			var adorno := "%s_%s" % [s, "epico" if q == 2 else "legendario"]
			if q >= 2 and (otra == "" or adorno in suya.get("adornos", [])):
				usa[adorno] = -1
		else:
			usa["sin_" + s] = -1
	var traje := int(suya.get("traje", 0)) + (2 if clase != "" and _suya.is_empty() and raza.ends_with("_hembra") else 0)
	_sumar_de_clase()
	var suyas := _de_forma(_elegidos(cara.get("tonos", [])))
	if cara.get("probando", false):
		suyas = _todas_de_forma()
	for s in suyas:
		usa[s] = -1
	_sumar("ojos", func(n: String) -> bool: return n.substr(0, n.length() - 2) in suyas)
	if _d.has("brasas"):
		_de_magia = Yunta.VIOLETA if str(equipo.get("arma", "")) == "epico" else _d["brasas"]
	var sh: Shader = load("res://juego3d/materiales/personaje.gdshader")
	var cuerpo := ShaderMaterial.new()
	cuerpo.shader = sh
	cuerpo.set_shader_parameter("por_clase", _d.has("rarezas"))
	cuerpo.set_shader_parameter("brasas", _d.has("brasas"))
	_mats = [cuerpo]
	_con_pelo = [cuerpo]
	var por := {}
	for mi: MeshInstance3D in _raiz.find_children("*", "MeshInstance3D", true, false):
		var n := String(mi.name)
		var nivel := int(n.get_slice("_", n.get_slice_count("_") - 1))
		var base := n.substr(0, n.length() - 2)
		mi.lod_bias = 128.0                                # los niveles los elige este script
		if base == "efectos" and _raiz.has_meta("efectos_suyos"):
			mi.free()                                      # su clase trae los suyos, con las mismas emociones
			continue
		if base == "efectos" or base == "efectos_" + clase:
			_efectos = mi
			mi.material_override = cuerpo
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.extra_cull_margin = 1.5
			mi.visible = false
			continue
		if base == "furia":
			_furia = mi
			_mat_fuego = ShaderMaterial.new()
			_mat_fuego.shader = load("res://juego3d/materiales/llamas_vivas.gdshader")
			mi.material_override = _mat_fuego
			if _d.has("brasas"):                           # el del Rottweiler es del color de sus hachas
				Yunta.tenir(_mat_fuego, str(equipo.get("arma", "superior")))
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.extra_cull_margin = 0.8
			mi.visible = false
			continue
		if not usa.has(base):
			mi.free()
			continue
		if int(usa[base]) < 0:
			mi.material_override = cuerpo
		else:
			if not por.has(base) and _mat_arma != null and (base.begins_with("arma_") and not _suya.is_empty() or (base == "arma" or base.begins_with("arma_")) and not _modos.is_empty()):
				por[base] = _mat_arma                      # las tres armas del Rastreador, el mismo
			if not por.has(base):
				var m := ShaderMaterial.new()
				m.shader = sh
				m.set_shader_parameter("equipo", true)
				m.set_shader_parameter("rareza", int(usa[base]))
				m.set_shader_parameter("traje", traje)
				_con_rampas(m, int(usa[base]))
				m.set_shader_parameter("por_clase", _d.has("rarezas"))
				m.set_shader_parameter("brasas", _d.has("brasas"))
				por[base] = m
				_mats.append(m)
				if base.begins_with("arma") and not base.begins_with("armadura"):
					_mat_arma = m
				elif base in ["pantalones", "armadura_monje"]:
					_con_pelo.append(m)
			mi.material_override = por[base]
		mi.extra_cull_margin = 0.6
		mi.visible = false
		_mallas[nivel][base] = mi
	pintar(cara.get("tonos", []))
	match int(usa.get("arma", 1) if _suya.is_empty() else RAREZA.get(str(equipo.get("arma", "superior")), 1)):
		0: _color = Color(0.86, 0.90, 0.95)
		1: _color = Color(0.55, 0.82, 1.0)
		2: _color = Color(0.80, 0.50, 1.0)
		3: _color = Color(1.0, 0.80, 0.36)


## Los que traen sus propios colores para cada rareza (datos.json, "rampas"): ocho familias de cinco tonos. personaje.gdshader cambia los de la superior por los de esta.
func _con_rampas(m: ShaderMaterial, rareza: int) -> void:
	var r: Dictionary = _d.get("rampas", {}).get(clase if clase != "" else str(_d.get("de_siempre", "chaman")), {})
	if r.is_empty() or rareza == 1:
		return
	m.set_shader_parameter("rampas", true)
	for k in [["rampa_antes", "superior"], ["rampa", RAREZA.find_key(rareza)]]:
		var v := PackedVector3Array()
		for c: Array in r[k[1]]:
			v.append(_v(c))
		m.set_shader_parameter(k[0], v)


## Las piezas de su otra clase: _vestir() se queda con las que usa.
func _sumar_de_clase() -> void:
	if not _suya.is_empty():
		_sumar(clase, func(_n: String) -> bool: return true)
	elif clase != "":
		_sumar("clases", func(n: String) -> bool: return clase in n)


## Cuelga del mismo esqueleto las mallas de otro archivo suyo (clases.glb, ojos.glb) que haga falta: las que digan que sí en `cual_`. Si su raza no lo trae, nada.
func _sumar(archivo: String, cual_: Callable) -> void:
	var g: Dictionary = _cache[raza]
	if not g.has(archivo):
		g[archivo] = {}
		var ruta := CARPETA % raza + archivo + ".glb"
		if ResourceLoader.exists(ruta):
			var e := (load(ruta) as PackedScene).instantiate()
			for mi: MeshInstance3D in e.find_children("*", "MeshInstance3D", true, false):
				g[archivo][String(mi.name)] = [mi.mesh, mi.skin]
			e.free()
	var modelo: MeshInstance3D = _raiz.find_children("cuerpo_0", "MeshInstance3D", true, false)[0]
	for n: String in g[archivo]:
		if cual_.call(n):
			var mi := MeshInstance3D.new()
			mi.name = n
			mi.mesh = g[archivo][n][0]
			mi.skin = g[archivo][n][1]
			modelo.get_parent().add_child(mi)
			mi.owner = modelo.owner
			mi.skeleton = modelo.skeleton
			if n.begins_with("efectos_"):
				_raiz.set_meta("efectos_suyos", true)


## Lo que eligió de cada rasgo (el orden de RASGOS). Un número que no existe cuenta como 0.
func _elegidos(t: Array) -> Array[int]:
	var hay := _de_elegir(raza)
	var q: Array[int] = []
	for i in RASGOS.size():
		var n := int(t[i]) if i < t.size() else 0
		q.append(n if n > 0 and n < (hay.get(RASGOS[i], []) as Array).size() else 0)
	return q


## Los rasgos que cambian la forma y no el color: qué mallas lleva puestas (datos.json, "v" de cada marca, cada melena y cada mirada). Lo del costado, solo si no lo tapa la armadura.
func _de_forma(q: Array[int]) -> Array:
	var out := []
	for r: String in DE_FORMA:
		var lista: Array = _de_elegir(raza).get(r, [])
		if not lista.is_empty():
			for m: String in lista[q[RASGOS.find(r)]].get("v", []):
				if not (equipo.has("armadura") and m.begins_with("sin_armadura")):
					out.append(m)
	var en: Dictionary = _mirada_de(q).get("en", {})       # la cicatriz que cruza el párpado cambia con el modelo de los ojos
	return out.map(func(m: String) -> String: return en.get(m, m)) if not en.is_empty() else out


## La opción de tonos.mirada que lleva: {} si su raza no trae más que sus ojos.
func _mirada_de(q: Array[int]) -> Dictionary:
	var lista: Array = _de_elegir(raza).get("mirada", [])
	return lista[q[RASGOS.find("mirada")]] if not lista.is_empty() else {}


func _todas_de_forma() -> Array:
	var out := {}
	for r: String in DE_FORMA:
		for o: Dictionary in _de_elegir(raza).get(r, []):
			for m: String in o.get("v", []) + o.get("en", {}).values():
				if not (equipo.has("armadura") and m.begins_with("sin_armadura")):
					out[m] = true
	return out.keys()


## Le pone lo que se eligió (RASGOS), sin volver a armarlo. brilla: con un destello, para que se note el cambio. Los rasgos que cambian la forma solo se pueden
## cambiar así si se armó con cara.probando (la pantalla de personalizar); si no, hay que armarlo de nuevo.
func pintar(t: Array, brilla := false) -> void:
	cara["tonos"] = t
	if brilla:
		_flash = 0.75
	var hay := _de_elegir(raza)
	var q := _elegidos(t)
	var distinto := false
	for i in RASGOS.size():
		distinto = distinto or (q[i] > 0 and not RASGOS[i] in DE_FORMA)
	var colores := PackedVector3Array()
	var zonas := Vector4i.ZERO
	_ojo = _mirada_de(q)
	for l in ["D", "I"]:
		_escalar("Parpado" + l, Vector3.ONE * _bulto(l))
	if _d.has("rarezas"):
		_pintar_por_clase(hay, q)
		return
	if distinto and not hay.has("pelaje"):                 # las que solo eligen los ojos: lo demás no trae con qué pintarse, y queda como es
		colores.resize(37)
		for k in 6:
			colores[16 + k] = _v(hay["ojo"][q[3]]["c"][k])
	elif distinto:
		var pelo: Array = hay["pelaje"][q[0]]["c"]
		var raya: Array = hay["raya"][q[1]]["c"]
		var nariz: Array = hay["nariz"][q[5]].get("c", []) if hay.has("nariz") else []
		zonas.w = 0 if nariz.is_empty() else 1
		for lista: Array in [pelo, raya, hay["ojo"][q[3]]["c"], pelo.slice(10, 13) if nariz.is_empty() else nariz]:
			for c: Array in lista:
				colores.append(_v(c))
		var como: Array = hay["claro"][q[4]]["z"] if hay.has("claro") else [0, 0, 0]
		for i in 3:                                        # pecho, guantes y calcetines: 0 como diga el modelo de rayas, 1 claros, 2 del pelaje, 3 negros, 4 del color de las rayas
			zonas[i] = 1 if int(como[i]) > 0 else 0
			for k in 4:
				match int(como[i]):
					2: colores.append(_grada(pelo.slice(0, 6), [0.14, 0.32, 0.50, 0.70][k]))
					3: colores.append(_v(hay["negro"][k]))
					4: colores.append(_grada(raya, k / 3.0))
					_: colores.append(_v(pelo[6 + k]))
	for m in _con_pelo:
		m.set_shader_parameter("pintado", distinto)
		if distinto:
			m.set_shader_parameter("dibujo", q[2])
			m.set_shader_parameter("paleta", colores)
			m.set_shader_parameter("zonas", zonas)
	if cara.get("probando", false):
		var suyas := _de_forma(q)
		_apagadas = {}
		for m in _todas_de_forma():
			if not m in suyas:
				_apagadas[m] = true
		if _nivel >= 0:
			_mostrar()
		if _ojo.has("cierra") and is_inside_tree():        # que los párpados queden ya a la medida de los ojos nuevos: el de las fotos chicas está quieto
			_ap.advance(0.0)
			_retoques(0.0)


## Las razas que traen en su archivo los colores de cada rareza y de lo que se elige (datos.json, «rarezas» y «tonos»), y en UV y UV2 de qué es cada cara
## (personaje.gdshader, por_clase): del 1 al 4, la ropa; 5 la piel, 6 la tinta, 7 lo rosado, 8 los ojos y 9 la borla de la cola. En la nariz manda la suya, si la eligió.
func _pintar_por_clase(hay: Dictionary, q: Array[int]) -> void:
	var de := func(rasgo: String) -> Dictionary:
		return hay[rasgo][q[RASGOS.find(rasgo)]] if hay.has(rasgo) else {}
	var piel: Dictionary = de.call("pelaje")
	var tinta: Dictionary = de.call("raya")
	var nariz: Dictionary = de.call("nariz")
	var suyos := {}                                        # clase -> [el tono del medio, el de los cantos claros]
	if q[0] > 0:
		suyos[5] = piel
		suyos[7] = piel["rosado"]
	if q[1] > 0:
		suyos[6] = tinta
		suyos[9] = tinta
	if q[5] > 0:
		suyos[10] = nariz
	var llevan := 0
	for z in de.call("dibujo").get("z", [1, 2, 3, 4, 5]):
		llevan |= 1 << int(z)
	var ojos := PackedVector3Array()
	for c: Array in de.call("ojo").get("c", []):
		ojos.append(_v(c))
	for m in _mats:
		var tonos_ := PackedVector3Array()
		tonos_.resize(22)
		var cambia := 0
		var de_ropa: Dictionary = {}
		if m.get_shader_parameter("equipo") == true:
			de_ropa = _d["rarezas"].get(["normal", "superior", "epico", "legendario"][int(m.get_shader_parameter("rareza"))], {})
		for k in range(1, 11):
			var par: Array = de_ropa.get(str(k), [])
			if suyos.has(k):
				par = [suyos[k]["medio"], suyos[k]["claro"]]
			if not par.is_empty():
				cambia |= 1 << k
				tonos_[k * 2] = _v(par[0])
				tonos_[k * 2 + 1] = _v(par[1])
		if q[3] > 0 and ojos.size() == 6:
			cambia |= 1 << 8
			m.set_shader_parameter("iris", ojos)
		m.set_shader_parameter("cambia", cambia)
		m.set_shader_parameter("tonos_clase", tonos_)
		m.set_shader_parameter("lleva_tinta", llevan)
		if piel.has("medio") or hay.has("base"):           # base: el color de siempre, en el que no es del tono del Esfinge
			m.set_shader_parameter("sin_tinta", _v(piel.get("medio", hay.get("base"))))


## Dónde tiene los ojos, en el espacio de quien lo lleva y con su porte: [el punto entre los dos, cuánto los separa].
func los_ojos() -> Array:
	var p := []
	for l in ["PupilaGD", "PupilaGI"]:
		p.append(transform * (global_transform.affine_inverse() * (_esq.global_transform * _esq.get_bone_global_pose(_h[l]).origin)))
	return [(p[0] + p[1]) / 2.0, (p[0] as Vector3).distance_to(p[1])]


func _grada(lista: Array, t: float) -> Vector3:
	var x := clampf(t, 0.0, 1.0) * (lista.size() - 1)
	var i := mini(int(x), lista.size() - 2)
	return _v(lista[i]).lerp(_v(lista[i + 1]), x - i)


func _ready() -> void:
	add_to_group("astra_calidad")                          # CalidadAuto le avisa cuando cambia la calidad
	add_to_group("personajes_vivos")                       # monstruo3d.gd le avisa cuando cae uno
	_proxima = randf_range(5.0, 9.0)
	_reloj = randf() * 10.0
	var cam := get_viewport().get_camera_3d()
	if get_viewport() is SubViewport and cam != null and cam.projection == Camera3D.PROJECTION_ORTHOGONAL:
		porte = 1.0                                        # un retrato o una ficha: está solo, y el marco es de la medida de un gato común
		_raiz.scale = Vector3.ONE
	_tocar(_clip_quieto(), 0.0)
	_elegir_nivel()
	_ap.advance(0.3 if get_viewport() is SubViewport else randf() * 2.0)
	_retoques(0.0)


func poner_calidad(n: int) -> void:
	_calidad = clampi(n, 0 if es_mio or _quien == null else 1, 3)
	for m in _mats:
		m.set_shader_parameter("calidad", _calidad)
	var sombra := GeometryInstance3D.SHADOW_CASTING_SETTING_ON if _calidad < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for d in _mallas:
		for k in d:
			(d[k] as MeshInstance3D).cast_shadow = sombra
	_nivel = -1
	_elegir_nivel()


## Cuánto sobresale de un gato común: lo que hay que subir el nombre y los avisos que van sobre la cabeza.
func sobra() -> float:
	return maxf(_alto, _alto_casco) * porte - ALTO


## Para el efecto de las habilidades de arma (golpe_arma.gd): dónde está la punta ahora.
func punta_arma() -> Vector3:
	if not con_arma or _punos:
		return palma(_mano)
	if not _modos.is_empty() and _d.has("bocas"):
		return boca()
	if _tira:                                              # la flecha, donde la toma la cuerda; si ya salió, donde estaba
		return lugar("Flecha").origin
	if _d.has("filos"):
		return filo("D")
	return _tr_hoja() * (_v(_hoja["eje"]) * float(_hoja["punta"]))


## La punta de una de sus dos dagas ("D" o "I"), en el mundo.
func filo(l: String) -> Vector3:
	return lugar("Daga" + l if _esq.find_bone("Daga" + l) >= 0 else "Mandoble") * _v(_d["filos"][l])


## De dónde sale el tiro: la boca del cañón que lleva ahora. mano: con las dos pistolas, "D" (izquierda) o "I" (derecha).
func boca(mano := "I") -> Vector3:
	var b: Array = _d["bocas"][_modo if _modo != "pistolas" else mano]
	return lugar(b[0]) * _v(b[1])


## La mira de su rifle, de donde sale el láser, en el mundo.
func de_la_mira() -> Vector3:
	var b: Array = _d["bocas"]["mira"]
	return lugar(b[0]) * _v(b[1])


## El medio de la palma de una mano ("D" o "I"), en el mundo.
func palma(l: String) -> Vector3:
	return _esq.global_transform * (_esq.get_bone_global_pose(_h["Mano" + l]) * _v(_d["palma"][l]))


func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


## Dónde está un hueso en el mundo, para los efectos que salen de ahí (el farol, la boca, el pecho).
func lugar(hueso: String) -> Transform3D:
	if not _h.has(hueso):
		_h[hueso] = _esq.find_bone(hueso)
	return _esq.global_transform * _esq.get_bone_global_pose(_h[hueso]) if int(_h[hueso]) >= 0 else global_transform


## La puerta del Mastín tibetano ("puerta" en datos.json). puerta(): en el mundo, con el centro de las tablas y sus ejes (x a lo ancho, y hacia arriba, z hacia donde mira).
func tiene_puerta() -> bool:
	return con_arma and _d.has("puerta")


func puerta_en_su_hueso() -> Transform3D:
	var p: Dictionary = _d["puerta"]
	return Transform3D(Basis(_v(p["lado"]), _v(p["arriba"]), _v(p["cara"])), _v(p["centro"]))


func puerta() -> Transform3D:
	return lugar("Puerta") * puerta_en_su_hueso()


## Una copia de lo que llevan esos huesos (lo que esté dibujado con el arma), con sus mismos materiales y en las medidas del primero: para lanzarla. Se arma una vez y se guarda.
func suelta(huesos: Array) -> Node3D:
	var n := Node3D.new()
	var nivel := clampi(_nivel, 0, 1)
	for base: String in _mallas[nivel]:
		if not base.begins_with("arma") or base.begins_with("armadura"):
			continue
		var mi: MeshInstance3D = _mallas[nivel][base]
		var clave := "%s %s %d %s" % [raza, base, nivel, huesos[0]]
		if not _sueltas.has(clave):
			_sueltas[clave] = _recortar(mi, huesos)
		if _sueltas[clave] == null:
			continue
		var copia := MeshInstance3D.new()
		copia.mesh = _sueltas[clave]
		copia.material_override = mi.material_override
		copia.lod_bias = 128.0
		copia.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(copia)
	return n


static var _sueltas := {}


## Los triángulos de esa malla que van con esos huesos, contados desde el primero.
func _recortar(mi: MeshInstance3D, huesos: Array) -> ArrayMesh:
	var piel := mi.skin
	var van := {}
	var a_hueso := Transform3D.IDENTITY
	for i in piel.get_bind_count():
		var nombre := String(piel.get_bind_name(i))
		if nombre == "":
			nombre = _esq.get_bone_name(piel.get_bind_bone(i))
		if nombre in huesos:
			van[i] = true
			if nombre == str(huesos[0]):
				a_hueso = piel.get_bind_pose(i)
	var sale := ArrayMesh.new()
	for s in mi.mesh.get_surface_count():
		var arr := mi.mesh.surface_get_arrays(s)
		var pos: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var nor: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
		var col: PackedColorArray = arr[Mesh.ARRAY_COLOR] if arr[Mesh.ARRAY_COLOR] != null else PackedColorArray()
		var uvs: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV] if arr[Mesh.ARRAY_TEX_UV] != null else PackedVector2Array()      # ahí va el color de la rareza
		var hue: PackedInt32Array = arr[Mesh.ARRAY_BONES]
		var ind: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
		var por := hue.size() / maxi(1, pos.size())
		var p2 := PackedVector3Array()
		var n2 := PackedVector3Array()
		var c2 := PackedColorArray()
		var u2 := PackedVector2Array()
		var i2 := PackedInt32Array()
		var ya := {}
		for t in range(0, ind.size(), 3):
			if not (van.has(hue[ind[t] * por]) and van.has(hue[ind[t + 1] * por]) and van.has(hue[ind[t + 2] * por])):
				continue
			for k in 3:
				var v := ind[t + k]
				if not ya.has(v):
					ya[v] = p2.size()
					p2.append(a_hueso * pos[v])
					n2.append((a_hueso.basis * nor[v]).normalized())
					if not col.is_empty():
						c2.append(col[v])
					if not uvs.is_empty():
						u2.append(uvs[v])
				i2.append(ya[v])
		if i2.is_empty():
			continue
		var out := []
		out.resize(Mesh.ARRAY_MAX)
		out[Mesh.ARRAY_VERTEX] = p2
		out[Mesh.ARRAY_NORMAL] = n2
		if not c2.is_empty():
			out[Mesh.ARRAY_COLOR] = c2
		if not u2.is_empty():
			out[Mesh.ARRAY_TEX_UV] = u2
		out[Mesh.ARRAY_INDEX] = i2
		sale.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
	return sale if sale.get_surface_count() > 0 else null


## Un hueso (y lo que cuelga de él) no se dibuja por un rato: la puerta, mientras vuela.
func esconder(hueso: String, segundos: float) -> void:
	lugar(hueso)
	_escondido[hueso] = _reloj + segundos


var _escondido := {}


func _esconder_huesos() -> void:
	for h in _escondido.keys():
		if _reloj < float(_escondido[h]):
			_esq.set_bone_pose_scale(_h[h], Vector3.ONE * 0.001)
		else:
			_esq.set_bone_pose_scale(_h[h], Vector3.ONE)
			_escondido.erase(h)


## Corta el gesto si todavía lo está haciendo.
func corta(clip: String) -> void:
	if _clip == clip and _que == GOLPE:
		_soltar(0.22)


func _tr_hoja() -> Transform3D:
	return _esq.global_transform * _esq.get_bone_global_pose(_h["Mandoble"])


# ------------------------------------------------------------------ cada cuadro

## Lo que lleva a la espalda, corrido para que la capa le quede debajo. Lo que no cabe con la mochila, adentro.
func _correr_huesos() -> void:
	var atras: Vector3 = _esq.get_bone_global_pose(_esq.find_bone("Pecho")).basis * Vector3(0, 0, -1)
	for c: Array in _corridos:
		if float(c[1]) <= 0.0:
			if _clip != "Don_tronco" and _clip != "Kawarimi":
				_esq.set_bone_pose_scale(c[0], Vector3.ONE * 0.001)
		else:
			var p := _esq.get_bone_parent(c[0])
			_esq.set_bone_pose_position(c[0], _esq.get_bone_pose_position(c[0]) + _esq.get_bone_global_pose(p).basis.inverse() * atras.normalized() * float(c[1]))


## Un gesto que responde a lo que le hicieron (el Iaidō que devuelve el golpe, la Sustitución): entra al tiro, haga lo que haga.
func responde(clip: String) -> void:
	if ko or not _info.has(clip):
		return
	if _que <= GOLPE:
		_que = NADA
	_pelea_hasta = _reloj + 5.0
	_hacer(clip, GOLPE, 0.03)


func _process(delta: float) -> void:
	delta = minf(delta, 0.1)
	_reloj += delta
	if _quien != null and is_instance_valid(_quien):
		_quien.contar_a(self)
	else:
		_deducir()
	_sentir(delta)
	_decidir(delta)
	_t0 = _t
	_t += delta * _ritmo
	if _cargando != "":
		_seguir_carga()
	_sonar_clip()
	_acomodar(delta)
	_cuadro += 1
	_debe += delta
	if _cuadro == 4 and _quien == null and get_viewport() is SubViewport \
			and (get_viewport() as SubViewport).render_target_update_mode in [SubViewport.UPDATE_ONCE, SubViewport.UPDATE_DISABLED]:
		set_process(false)                                 # es un retrato: ya se sacó la foto
		return
	if _cuadro % 8 == 0 or _nivel < 0:
		_elegir_nivel()
	var cada := 1 if _tam > 0.10 or es_mio else (2 if _tam > 0.04 else 4)
	if not _se_ve and not es_mio:
		_debe = minf(_debe, 0.6)
		return
	if (_cuadro + get_instance_id()) % cada != 0:
		return
	_avanzar(_debe)
	_debe = 0.0


## En un visor: el cuadro que dejaron a la vista dice qué hace.
func _deducir() -> void:
	if _cuadros.is_empty() or not is_instance_valid(_cuadros[0]):
		return
	var i := 0
	for k in _cuadros.size():
		if _cuadros[k].visible:
			i = k
	moviendo = i == 1 or i == 2
	if i >= 3 and _que < GOLPE:
		golpes += 1
	if _golpes_vistos < 0:
		_golpes_vistos = golpes
	transform = _cuadros[i].transform


## El tiempo pasa por los huesos: el cuerpo entero y, si pega mientras corre, las piernas aparte.
func _avanzar(dt: float) -> void:
	if _estatua > 0.0:
		return
	_ap.advance(dt)
	if _al_tiro > 0.0:
		_al_tiro -= dt
		_arma_en_la_mano()
	if _apoya.has(_clip) and _sin_apoyo():
		_soltar_brazos()
	if _piernas:
		var qa := _esq.get_bone_pose_rotation(_h["Cadera"])
		_ap2.advance(dt)
		var qb := _esq.get_bone_pose_rotation(_h["Cadera"])
		# el torso sigue apuntando a donde apunta el golpe, aunque la cadera vaya corriendo
		_esq.set_bone_pose_rotation(_h["Torso"], (qb.inverse() * qa) * _esq.get_bone_pose_rotation(_h["Torso"]))
		if _suelta_piernas > 0.0:
			_suelta_piernas -= dt
			if _suelta_piernas <= 0.0:
				_piernas = false
				_ap2.stop(true)
	_retoques(dt)
	if not _de_magia.is_empty():
		_encender_tinta()
	if not _escondido.is_empty():
		_esconder_huesos()
	if not _corridos.is_empty():
		_correr_huesos()
	if _se_borra and (borrado or _velo > 0.0):
		_velar(dt)
	_pasar_estela(dt)


## Al hacerse invisible se deshace desde los pies y le quedan el borde morado y los ojos; al volver, al revés. Lo dibuja el mismo personaje.gdshader con una parte más
## al final: va en otro sombreador, que solo se usa mientras tanto, porque la transparencia le cuesta caro al celular.
func _velar(dt: float) -> void:
	if borrado and _velo == 0.0 and _velo_espera < 0.18 and _clip == "Invisible":
		_velo_espera += dt                                 # el gesto primero cruza las dagas
		return
	var antes := _velo
	_velo = move_toward(_velo, 1.0 if borrado else 0.0, dt / (0.37 if borrado else 0.30))
	if not borrado and _velo <= 0.0:
		_velo_espera = 0.0
		_poner_velo(false)
		return
	if antes == 0.0:
		_poner_velo(true)
	if _velo != antes:
		for m in _mats:
			m.set_shader_parameter("velo", _velo * _alto * 1.25 * porte)


func _poner_velo(si: bool) -> void:
	if si and _sh_velo == null:
		_sh_velo = Shader.new()
		var c: String = (load("res://juego3d/materiales/personaje.gdshader") as Shader).code
		c = c.replace("render_mode cull_back,", "render_mode cull_back, depth_draw_always,").replace("varying float mira_arriba;", "uniform float velo = 0.0;\nvarying float mira_arriba;")
		_sh_velo.code = c.substr(0, c.rfind("}")) + VELO + "}\n"
	for m in _mats:
		m.shader = _sh_velo if si else load("res://juego3d/materiales/personaje.gdshader")
		m.set_shader_parameter("velo", 0.0)
	for d in _mallas:
		for k in d:
			(d[k] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if si or _calidad >= 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON


const VELO := """
	float sube = velo - (pos_mundo.y - MODEL_MATRIX[3].y) + 0.05 * sin(pos_mundo.x * 23.0 + pos_mundo.z * 17.0);
	bool ojo = int(UV.x * 8.0 + 0.5) == 8;
	if (sube > 0.0 && !ojo) {
		float canto = pow(1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0), 2.0);
		float linea = exp(-sube * 9.0);
		ALBEDO = vec3(0.0);
		SPECULAR = 0.0;
		METALLIC = 0.0;
		EMISSION = mix(vec3(0.34, 0.12, 0.95), vec3(0.72, 0.48, 1.0), max(canto * canto, linea));
		ALPHA = clamp(0.05 + 0.75 * canto + 0.8 * linea, 0.0, 1.0);
	} else {
		ALPHA = 1.0;
	}
"""


# ------------------------------------------------------------------ clips

func _tocar(clip: String, mezcla := 0.16, ritmo := 1.0) -> void:
	if not _info.has(clip):
		return
	var i: Dictionary = _info[clip]
	if _rodea.is_empty():
		_al_tiro = mezcla + 0.02 if con_arma and _clip in _clavado and not clip in _clavado else 0.0
	elif con_arma and _clip != "" and (_clip in _clavado) != (clip in _clavado):
		var torso := _esq.get_bone_global_pose(_h["Torso"]).affine_inverse()
		_viene = _cadenas.map(func(c: Array) -> Transform3D: return torso * _esq.get_bone_global_pose(_esq.find_bone(c[-1])))
		_al_total = maxf(mezcla, 0.12) + 0.04
		_al_tiro = _al_total
	_clip = clip
	if not _modos.is_empty() and _ver_arma() and _nivel >= 0:
		_mostrar()
	_ritmo = ritmo
	_t = 0.0
	_t0 = -0.0001
	_fin = float(i["t"])
	if _ap.current_animation == str(i["anim"]):
		_ap.stop(true)                                     # el mismo golpe otra vez: desde el principio, mezclando
	_ap.play(str(i["anim"]), mezcla, float(i["k"]) * ritmo)
	_cargando = ""
	if _efectos != null:
		_efectos.visible = clip in _con_efectos and _nivel < 2


## Estaba clavado en el suelo y lo cortaron: el mandoble aparece donde lo lleva la animación que empieza (respecto del torso) y la mano llega ahí enseguida.
## Mezclándolo como al resto, la hoja barre la cabeza y el pecho.
func _arma_en_la_mano() -> void:
	if not _arma_en.has(_clip):
		var a := _ap.get_animation(str(_info[_clip]["anim"]))
		var pistas := {}
		for i in a.get_track_count():
			pistas["%s %d" % [a.track_get_path(i).get_concatenated_subnames(), a.track_get_type(i)]] = i
		var l := [a]
		for cadena: Array in _cadenas:
			l.append(cadena.map(func(n: String) -> Array:
				return [_esq.find_bone(n), pistas.get("%s %d" % [n, Animation.TYPE_ROTATION_3D], -1), pistas.get("%s %d" % [n, Animation.TYPE_POSITION_3D], -1)]))
		_arma_en[_clip] = l
	var todo: Array = _arma_en[_clip]
	var an: Animation = todo[0]
	var t := _t * float(_info[_clip]["k"])
	for k in range(1, todo.size()):
		var q: Array = todo[k]
		var rel := Transform3D.IDENTITY
		for h: Array in q:
			var re := _esq.get_bone_rest(h[0])
			rel *= Transform3D(Basis(an.rotation_track_interpolate(h[1], t)) if h[1] >= 0 else re.basis, an.position_track_interpolate(h[2], t) if h[2] >= 0 else re.origin)
		if not _rodea.is_empty() and _al_tiro > 0.0:
			rel = _por_afuera(_viene[k - 1], rel, smoothstep(0.0, 1.0, 1.0 - _al_tiro / _al_total), _rodea.get(_cadenas[k - 1][-1], Vector3.ZERO))
		var va := _esq.get_bone_global_pose(q[-2][0]).affine_inverse() * _esq.get_bone_global_pose(_h["Torso"]) * rel
		_esq.set_bone_pose_rotation(q[-1][0], va.basis.get_rotation_quaternion())
		_esq.set_bone_pose_position(q[-1][0], va.origin)


## De cómo la tenía a cómo la va a tener (las dos, respecto del torso). Si tiene que darse vuelta entera, pasa por el lado de afuera: derecho, cruzaría el pecho.
func _por_afuera(a: Transform3D, b: Transform3D, u: float, afuera: Vector3) -> Transform3D:
	var qa := a.basis.get_rotation_quaternion()
	var qb := b.basis.get_rotation_quaternion()
	var lugar := a.origin.lerp(b.origin, u)
	var eje := _v(_hoja["eje"]) if afuera != Vector3.ZERO else Vector3.UP
	if afuera == Vector3.ZERO or (qa * eje).dot(qb * eje) > -0.1:
		return Transform3D(Basis(qa.slerp(qb, u)), lugar)
	afuera = afuera.normalized()
	var medio := Quaternion((qa * eje).normalized(), afuera) * qa
	return Transform3D(Basis(qa.slerp(medio, u * 2.0) if u < 0.5 else medio.slerp(qb, u * 2.0 - 1.0)), lugar + afuera * 0.4 * u * (1.0 - u))


## Sin la puerta ni la maza, la mano que en este gesto va apoyada en ellas quedaría en el aire: mientras tanto, ese brazo cuelga como cuando no lleva nada.
func _soltar_brazos() -> void:
	var a := _ap.get_animation(str(_info["Libre"]["anim"]))
	if _brazos.is_empty():
		for l in ["D", "I"]:
			var q := []
			for n in ["Hombro", "Hombrera", "Brazo", "Antebrazo", "Mano", "Dedos", "Puntas", "Pulgar"]:
				var h := _esq.find_bone(n + l)
				for i in a.get_track_count():
					if h >= 0 and a.track_get_type(i) == Animation.TYPE_ROTATION_3D and String(a.track_get_path(i).get_concatenated_subnames()) == n + l:
						q.append([h, i])
			_brazos.append(q)
	var t := fmod(_t, _fin) if _clip == _base else _t
	var k: Array = _apoya[_clip]
	var i := 0
	while i < k.size() - 2 and t > float(k[i + 1][0]):
		i += 1
	var u := clampf((t - float(k[i][0])) / maxf(0.001, float(k[i + 1][0]) - float(k[i][0])), 0.0, 1.0)
	for l in 2:
		var w := lerpf(float(k[i][l + 1]), float(k[i + 1][l + 1]), u)
		if w > 0.01:
			for q: Array in _brazos[l]:
				_esq.set_bone_pose_rotation(q[0], _esq.get_bone_pose_rotation(q[0]).slerp(a.rotation_track_interpolate(q[1], fmod(_reloj, a.length)), w))


## La animación de las piernas de un clip: la misma, sin nada de la cintura para arriba.
func _solo_piernas(clip: String) -> String:
	var a := str(_info[clip]["anim"])
	var lib: AnimationLibrary = _cache[raza]["piernas"]
	if not lib.has_animation(a):
		var o: Animation = _ap.get_animation(a).duplicate(true)
		for i in range(o.get_track_count() - 1, -1, -1):
			if not _es_de_piernas(String(o.track_get_path(i).get_concatenated_subnames())):
				o.remove_track(i)
		lib.add_animation(a, o)
	return a


func _es_de_piernas(hueso: String) -> bool:                 # en la lista, "Cola*" son todos los que empiezan así
	return hueso in _huesos_piernas or _huesos_piernas.any(func(p: String) -> bool: return p.ends_with("*") and hueso.begins_with(p.trim_suffix("*")))


func _tocar_piernas(clip: String, mezcla: float, ritmo: float, desde := -1.0) -> void:
	var a := _solo_piernas(clip)
	var k := float(_info[clip]["k"])
	_ap2.play(a, mezcla, k * ritmo)
	if desde >= 0.0:
		_ap2.seek(desde * k, false)


## Una acción de una sola vez. que: cuánto pesa.
func _hacer(clip: String, que: int, mezcla := 0.07, ritmo := 1.0, sigue := "") -> bool:
	if not _info.has(clip) or que < _que:
		return false
	if _piernas and _suelta_piernas > 0.0:
		_suelta_piernas = 0.0                              # venía soltándolas: que sigan corriendo
	_que = que
	_sigue = sigue
	_luego.clear()
	_racha = 0.0
	_modo_ocio = 0
	_tocar(clip, mezcla, ritmo)
	return true


## Baila. Con espada, primero la clava y al final la recoge. vueltas: 0 = hasta que haga otra cosa.
func _bailar(vueltas: int) -> bool:
	if not con_arma or not _info.has("Planta"):
		return _hacer("Baile", GESTO, 0.16, 1.0, "Baile" if vueltas == 0 else "")
	if not _hacer("Planta", GESTO, 0.10, 1.0, "Baile" if vueltas == 0 else ""):
		return false
	for i in vueltas:
		_luego.append("Baile")
	if vueltas > 0:
		_luego.append("Recoge")
	return true


## Terminó (o se cortó): vuelve a lo que estaría haciendo.
func _soltar(mezcla := 0.16) -> void:
	_que = NADA
	_sigue = ""
	_luego.clear()
	_base = ""
	_elegir_base(mezcla)


## ¿Las piernas van por su cuenta? Pega o lanza mientras corre (o en el aire).
func _acomodar(_delta: float) -> void:
	var puede := _que == GOLPE or _que == DOLOR
	var corre := puede and (moviendo or _en_aire) and not ko and not montado and not _clip in ["Embestida", "Aplastante", "Teletransporte"] and not _clip in _entero
	if corre and (not _piernas or _suelta_piernas > 0.0):
		var b := _clip_base()
		if not _piernas:
			_piernas = true
			_tocar_piernas(_clip, 0.0, _ritmo, _t)         # arranca donde están y de ahí pasa a correr: sin saltos
			_ap2.advance(0.0)
		_suelta_piernas = 0.0
		_tocar_piernas(b[0], 0.12, b[1])
		_base = b[0]
	elif _piernas and _suelta_piernas <= 0.0:
		if corre:
			var b := _clip_base()
			if b[0] != _base:
				_base = b[0]
				_tocar_piernas(b[0], 0.12, b[1])
			else:
				_ap2.speed_scale = 1.0
		elif puede:                                        # frenó en medio del golpe: las piernas vuelven a las del golpe
			_tocar_piernas(_clip, 0.14, _ritmo, _t)
			_suelta_piernas = 0.15


# ------------------------------------------------------------------ qué le toca hacer

func _clip_quieto() -> String:
	return "Idle" if con_arma else "Libre"


## [clip, velocidad] de lo que hace el cuerpo cuando no está en otra cosa. El más grande da pasos más largos: a la misma velocidad mueve las patas más lento.
func _clip_base() -> Array:
	var v := rapidez / porte
	if montado:
		return ["Monta_corre", 1.0] if monta_corre else ["Monta", 1.0]
	if _en_aire or _volando_de_un_golpe:
		return ["Aire", 1.0]
	if moviendo:
		if v < 1.75:
			return ["Caminar" if con_arma else "Caminar_libre", clampf(v / V_CAMINA, 0.6, 1.6)]
		return ["Correr" if con_arma else "Correr_libre", clampf(v / V_CORRE, 0.72, 1.5)]
	if _modo_ocio == 1:
		return ["Sentado", 1.0]
	if _modo_ocio == 2:
		return ["Dormido", 1.0]
	if en_pelea():
		return ["Guardia" if con_arma else "Guardia_libre", 1.0]
	if vida > 0.0 and vida < 0.25 * vida_max:
		return ["Herido" if con_arma else "Guardia_libre", 1.0]
	return [_clip_quieto(), 1.0]


func en_pelea() -> bool:
	return _reloj < _pelea_hasta


func _elegir_base(mezcla := 0.16) -> void:
	var b := _clip_base()
	if b[0] == _base and _clip == _base:
		if absf(_ritmo - float(b[1])) > 0.03:              # el mismo paso, más rápido o más lento
			_ritmo = float(b[1])
			_ap.speed_scale = 1.0
			_ap.play(str(_info[_clip]["anim"]), -1, float(_info[_clip]["k"]) * _ritmo)
		return
	var antes := _base
	_base = b[0]
	var pos := -1.0
	if _piernas:                                           # sigue el paso que ya llevaban las piernas
		if _ap2.current_animation == str(_info[_base]["anim"]):
			pos = _ap2.current_animation_position / float(_info[_base]["k"])
		_suelta_piernas = mezcla + 0.01
	elif antes in ["Correr", "Caminar", "Correr_libre", "Caminar_libre"] and _base in ["Correr", "Caminar", "Correr_libre", "Caminar_libre"]:
		pos = fmod(_t / float(_info[antes]["t"]), 1.0) * float(_info[_base]["t"])
	_tocar(_base, mezcla, float(b[1]))
	if pos >= 0.0:
		_ap.seek(pos * float(_info[_base]["k"]), false)
		_t = pos
		_t0 = pos


func _decidir(delta: float) -> void:
	if _tira:
		_tensar()
	# el aire: un escalón no cuenta
	_aire = 0.0 if suelo or montado else _aire + delta
	var salta := not suelo and not montado and vy > 2.0 and _aire < 0.10
	var estaba := _en_aire
	_en_aire = not suelo and not montado and (_aire > 0.12 or vy > 2.0) and not ko
	if ko:
		if not _ko_antes:
			_ko_antes = true
			_que = NADA
			_piernas = false
			_ap2.stop(true)
			_pendientes.clear()
			_hacer("Cae", CAIDO, 0.08, 1.0, "Caido")
	elif _ko_antes:
		_ko_antes = false
		_que = NADA
		_vida_antes = vida
		_hacer("Levanta", GESTO if moviendo else GOLPE, 0.10)
		_pendientes = [["Tristeza", _reloj + 9.0]]
	_controles()
	if _que != NADA:
		if _t >= _fin - 0.02 * _ritmo:
			if not _luego.is_empty() and _que == GESTO:
				_tocar(_luego.pop_front(), 0.10)
			elif not _luego.is_empty() and _que == GOLPE and _racha > 0.0:
				_pega_de_la_racha(_luego.pop_front())
			elif _sigue != "" and (_que != CAIDO or ko):
				_tocar(_sigue, 0.12)
				_sigue = _clip if float(_info[_clip]["t"]) > 0.0 and (_clip in ["Caido", "Aturdido", "Sentado", "Dormido", "Baile", "Cargado"] or (_clip == _canta and _reloj < _canta_hasta)) else ""
			elif _que != CAIDO:
				_soltar(0.18)
		elif _que == GESTO and (moviendo or _en_aire or montado or _volando_de_un_golpe):
			_soltar(0.12 if not _clip in _clavado else 0.08)
			if con_arma and _rodea.is_empty():
				_al_tiro = 0.12                            # tenía el mandoble en cualquier parte: que vuelva derecho al hombro
		return
	# en el suelo o en el aire, sin nada especial
	if salta and not estaba:
		_base = ""
		_tocar("Salto", 0.05)
		return
	if _clip == "Salto":
		if _en_aire and _t < _fin - 0.03:
			return
	if estaba and not _en_aire and not moviendo and not montado:
		_base = ""
		_tocar("Aterriza", 0.05)
		return
	if _clip == "Aterriza" and not moviendo and not _en_aire and _t < _fin - 0.05:
		return
	_ocio(delta)
	if _que == NADA:
		_elegir_base(0.12 if moviendo else 0.18)


## Aturdido, congelado, derribado...: lo que le hacen los demás.
func _controles() -> void:
	var e = estados if estados != null and is_instance_valid(estados) else null
	var duro: bool = e != null and (e.tiene("congelado") or e.tiene("petrificado"))
	_estatua = 1.0 if duro else 0.0
	for m in _mats:
		m.set_shader_parameter("hielo", 1.0 if duro and e.tiene("congelado") else 0.0)
		m.set_shader_parameter("piedra", 1.0 if duro and e.tiene("petrificado") else 0.0)
	if ko or e == null:
		_volando_de_un_golpe = false
		if _que == CONTROL and not ko:
			_soltar(0.2)
		return
	_volando_de_un_golpe = e.tiene("elevado")
	var mareado: bool = e.tiene("aturdido") or e.tiene("paralizado") or e.tiene("aterrorizado")
	var tumbado: bool = e.tiene("derribado")
	if tumbado and _clip != "Cae" and _clip != "Caido":
		_que = NADA
		_hacer("Cae", CONTROL, 0.06, 1.35, "Caido")
	elif mareado and not tumbado and _clip != "Aturdido":
		_que = NADA
		_hacer("Aturdido", CONTROL, 0.10, 1.0, "Aturdido")
	elif not mareado and not tumbado and _que == CONTROL:
		var caido := _clip == "Caido" or _clip == "Cae"
		_soltar(0.2)
		if caido and not moviendo:
			_hacer("Levanta", DOLOR, 0.10, 1.4)


# ------------------------------------------------------------------ lo que le pasa

## Ataque básico: la seguidilla de tres, igual en todas las pantallas (sale de cuántos golpes lleva).
func _pegar() -> void:
	_pelea_hasta = _reloj + 5.0
	var ritmo := 0.8 / maxf(0.15, dur_ataque)
	if con_arma:
		_estela.color = _color
		if de_lejos and not _lanza.is_empty():
			_hacer(_lanza[posmod(golpes, _lanza.size())], GOLPE, 0.06, ritmo)
		elif _hacer("Ataque%d" % (posmod(golpes, 3) + 1), GOLPE, 0.06, ritmo) and _tajos:
			if _punos and _suya.is_empty():
				PunosSiames.basico(self, _quien, _clip, ritmo)
			elif _punos:
				Punos.basico(self, _quien, _clip, ritmo)
			elif raza.begins_with("gato_gato_rubio"):
				Katana.basico(self, _quien, _clip, ritmo)
			elif raza.begins_with("perro_rottweiler"):
				Yunta.basico(self, _quien, _clip, ritmo)
			else:
				Tajos.basico(self, _quien, _clip, ritmo)
	else:
		_hacer("Zarpazo%d" % (posmod(golpes, 2) + 1), GOLPE, 0.05, ritmo)


## Una racha de golpes rápidos (Ráfaga de puños): alterna las animaciones y corta cada una apenas pegó.
func _pega_de_la_racha(clip: String) -> void:
	var ritmo := RACHA_HASTA / _racha
	_tocar(clip, 0.03, ritmo)
	_t = RACHA_DESDE
	_ap.seek(RACHA_DESDE * float(_info[clip]["k"]), false)
	_fin = RACHA_DESDE + (RACHA_HASTA - RACHA_DESDE if _luego.is_empty() else _racha * ritmo - 0.02)
	if _luego.is_empty():                                  # el último termina entero
		_fin = float(_info[clip]["t"])


## La llama lanzador.gd al lanzar cualquier habilidad, en todas las pantallas. id: "maine_coon__rugido".
func habilidad(id: String, color := Color.WHITE) -> void:
	var clip := str(_habilidades.get(id.get_slice("__", 1), ""))
	var ritmo := 1.0
	_canta = ""
	if CLASES.has(clase) and _suya.is_empty() and not id.begins_with("maine_coon__"):
		var h: Array = CLASES[clase]["habilidades"].get(id.get_slice("__", 1), ["", 1.0])
		if h[0] is Array:
			if not ko and _hacer(h[0][0], GOLPE, 0.03):
				_pelea_hasta = _reloj + 5.0
				_racha = float(h[1])
				for i in range(1, int(h[2])):
					_luego.append(str(h[0][i % (h[0] as Array).size()]))
				_pega_de_la_racha(h[0][0])
			return
		clip = str(h[0])
		ritmo = float(h[1])
	if clip == "" or ko:
		return
	_modo_de(clip)
	_pelea_hasta = _reloj + 5.0
	_estela.color = _color.lerp(color, 0.85) if color != Color.WHITE else _color
	if _cargando == clip:
		_lanza_lo_cargado()
		return
	if not _hacer(clip, GOLPE, 0.05, ritmo):
		return
	if float(_sale.get(clip, 0.0)) > SUELTA + 0.05:        # no se lo vio cargar: que se suelte igual cuando toca
		_saltar_a(float(_sale[clip]) - SUELTA)
	if clip == "Furia":
		furia(10.0)


## Mientras carga una habilidad (lanzador.mostrar_carga, en todas las pantallas): lo que hace hasta que la suelta. Si la suya no trae nada, sigue como estaba.
func cantar(id: String, segundos: float, color := Color.WHITE) -> void:
	var clip := str(_carga.get(id.get_slice("__", 1), ""))
	if clip == "" or ko:
		return
	_pelea_hasta = _reloj + 5.0
	_modo_de(clip)
	_estela.color = _color.lerp(color, 0.85)
	if _hacer(clip, GOLPE, 0.12, 1.0, clip):
		_canta = clip
		_canta_hasta = _reloj + segundos + 0.4             # si nadie avisa que la soltó, no se queda ahí


## Se la cortaron.
func dejar_de_cantar() -> void:
	if _canta != "" and _clip == _canta:
		_soltar(0.2)
	_canta = ""


## Disparo cargado: mientras aprieta, tira de la cuerda, y cuando no da más la aguanta temblando hasta que suelte (habilidad()) o se la corten.
func _tensar() -> void:
	if tensando >= 0.0 and not ko and _que <= GOLPE:
		_pelea_hasta = _reloj + 5.0
		if not _clip in ["Disparo_cargado", "Cargado"]:
			_que = NADA
			_hacer("Disparo_cargado", GOLPE, 0.08, 1.0, "Cargado")
		elif _clip == "Disparo_cargado" and _t >= MAU_TENSO:
			_tocar("Cargado", 0.06)
			_sigue = "Cargado"
	elif _clip == "Cargado" or (_clip == "Disparo_cargado" and _sigue == "Cargado"):
		_soltar(0.16)                                      # la soltó sin disparar


## Empieza a cargar un hechizo (lanzador.gd, mostrar_carga, en todas las pantallas): la animación del hechizo empieza ya, y llega al momento de soltarlo cuando termina la carga.
func cargar(id: String, segundos: float) -> void:
	var clip := str(_habilidades.get(id.get_slice("__", 1), "")) if clase == "" else ""
	var hasta := float(_sale.get(clip, 0.0)) - SUELTA
	if ko or hasta < 0.05 or not _hacer(clip, GOLPE, 0.10, hasta / maxf(0.1, segundos)):
		return
	_pelea_hasta = _reloj + segundos + 5.0
	_cargando = clip
	_espera_en = hasta
	_espera_hasta = _reloj + segundos + 0.7


## Se movió, lo aturdieron o cambió de idea: no lo lanza.
func cortar_carga() -> void:
	if _cargando != "":
		_cargando = ""
		_soltar(0.22)


func _seguir_carga() -> void:
	if _clip != _cargando or _que != GOLPE:
		_cargando = ""
	elif _t >= _espera_en and _ritmo > 0.0:                # ya está listo: aguanta ahí hasta que salga
		_ritmo = 0.0
		_ap.play(str(_info[_clip]["anim"]), -1, 0.0)
	elif _reloj > _espera_hasta:
		cortar_carga()


func _lanza_lo_cargado() -> void:
	var clip := _cargando
	_cargando = ""
	_ritmo = 1.0
	_ap.play(str(_info[clip]["anim"]), -1, float(_info[clip]["k"]))
	if absf(_t - _espera_en) > 0.08:
		_saltar_a(_espera_en)


## La animación en curso, desde ese segundo.
func _saltar_a(t: float) -> void:
	_ap.seek(t * float(_info[_clip]["k"]), false)
	_t = t
	_t0 = t - 0.0001


## Los dibujos de la piel se le encienden con la magia: cuánto, lo dicen sus animaciones con la escala de un hueso por elemento.
func _encender_tinta() -> void:
	var c := Vector3.ZERO
	if _calidad < 3:
		for h: String in _de_magia:
			var k := _esq.get_bone_pose_scale(_h[h]).x
			if _d.has("brasas"):                           # el Rottweiler: mientras menos vida le queda, más se le encienden (es su pasiva «Mientras más duele»); y respiran
				if vida > 0.0 and not ko:
					k = maxf(k, 0.60 * (1.0 - vida / maxf(1.0, vida_max)))
				k *= 0.90 + 0.10 * sin(_reloj * 2.7) + 0.06 * sin(_reloj * 7.3)
			if k > 0.02:
				c += _v(_de_magia[h]) * k
	if c.distance_squared_to(_prende) > 0.00001:
		_prende = c
		for m in _mats:
			m.set_shader_parameter("prende", c)


## Melena, cola y filo en llamas.
func furia(segundos: float) -> void:
	_furia_hasta = _reloj + segundos


## El corazón encendido (Rugido): un resplandor cálido en el contorno.
func encender(segundos: float, cuanto: float) -> void:
	_animo_hasta = _reloj + segundos
	_animo = cuanto


## Se le junta nieve encima (Pelaje de nieve, del Mastín tibetano). cuanto: 1 = hasta los flancos; 0,5 = solo arriba.
## Con `cae`, la nieve es su escudo: cada golpe le bota un poco, y cuando el escudo se gasta se le cae toda.
func nevar(segundos: float, cuanto := 1.0, cae := Callable()) -> void:
	_nieve_hasta = _reloj + segundos
	_nieve_meta = cuanto
	_nieve_cae = cae
	_nieve_queda = -1.0


## Lo que le queda de nieve según lo que le queda de escudo.
func _nieve_de_escudo() -> float:
	var k: float = estados.escudo_queda() if is_instance_valid(estados) else 0.0
	if _nieve_queda < 0.0:                # el escudo llega un cuadro después que la nieve; en la pantalla de los demás no llega nunca
		if k > 0.0:
			_nieve_queda = k
		return 1.0
	if k < _nieve_queda - 0.001:
		_nieve_queda = k
		if _nieve_cae.is_valid():
			_nieve_cae.call(k <= 0.0)
		if k <= 0.0:
			_nieve_hasta = _reloj
	return lerpf(0.45, 1.0, k)


## Le quitaron vida. fuerte: cuánto, respecto de toda la que tiene.
func _golpeado(fuerte: float) -> void:
	var tranquilo := not en_pelea()
	_pelea_hasta = _reloj + 5.0
	_flash = 1.0
	var lado := -1.0 if randf() < 0.5 else 1.0
	_sacudon = Vector3(-0.16 - 0.5 * minf(fuerte, 0.3), 0.14 * lado, 0.12 * lado) * (0.7 + 1.6 * minf(fuerte, 0.3))
	if moviendo or _en_aire or montado:
		return
	if tranquilo and _quieto > 3.0 and _que <= GESTO:
		_que = NADA
		_hacer("Sorpresa", GESTO, 0.04)
	elif _que < DOLOR:
		if fuerte >= 0.16:
			_hacer("Impacto_fuerte", DOLOR, 0.04)
		elif fuerte >= 0.03:
			_hacer("Impacto", DOLOR, 0.04)


## Cayó un monstruo (monstruo3d.gd, en todas las pantallas). Si estaba peleando ahí: se le pasa luego la tensión y, si era un jefe o minijefe, lo celebra.
func vio_caer(m: Node3D, grande: bool) -> void:
	if _quien == null or not is_instance_valid(_quien) or ko or not en_pelea() or not is_inside_tree() \
			or global_position.distance_to(m.global_position) > (16.0 if grande else 4.5):
		return
	if enemigo_cerca == m:
		enemigo_cerca = null
	# el mismo dado en todas las pantallas: uno de cada tres
	siente("gana", grande, 0.1 if posmod(hash([m.get("indice_red"), m.get("generacion"), str(_quien.get("nombre"))]), 3) == 0 else 0.9)
	for o in get_tree().get_nodes_in_group("objetivo_combate"):
		if o != m and o is Node3D and str(o.get("_estado")) == "caza" and (o as Node3D).global_position.distance_to(global_position) < 7.0:
			return                                         # todavía hay otro encima
	_pelea_hasta = minf(_pelea_hasta, _reloj + 0.9)


## Para lo que el juego sabe y él no: "gana" (derrotó a uno; fuerte = era un jefe o minijefe), "nivel", "mimo" (lo curó otro).
func siente(que: String, fuerte := false, dado := -1.0) -> void:
	if _que == GESTO and _clip == "Baile" and _sigue != "":
		_sigue = ""                                        # el baile pedido no termina solo
		if con_arma and _info.has("Recoge"):
			_tocar("Recoge", 0.12)
		else:
			_soltar(0.2)
	match que:
		"nivel":
			_pendientes = [["Victoria", _reloj + 7.0]]
		"gana":
			if fuerte:                                     # si justo subió de nivel, primero eso
				_pendientes = _pendientes.filter(func(p: Array) -> bool: return p[0] == "Victoria") + [["Orgullo", _reloj + 10.0], ["Baile", _reloj + 15.0]]
			elif _pendientes.is_empty() and (dado if dado >= 0.0 else randf()) < 0.34:
				_pendientes = [["Orgullo" if vida < 0.8 * vida_max else "Risa", _reloj + 7.0]]
		"mimo":
			if _pendientes.is_empty():
				_pendientes = [["Carino", _reloj + 6.0]]


## Una emoción pedida desde afuera (si está quieto y tranquilo). "" si no puede.
func emocion(clip: String) -> bool:
	if ko or moviendo or montado or _en_aire or _que > GESTO:
		return false
	_que = NADA
	return _bailar(0) if clip == "Baile" else _hacer(clip, GESTO, 0.16)


func _sentir(delta: float) -> void:
	# ataque básico
	if _golpes_vistos < 0:
		_golpes_vistos = golpes
	elif golpes != _golpes_vistos:
		_golpes_vistos = golpes
		if not ko:
			if _que == GOLPE:
				_que = NADA
			_pegar()
	# vida
	_edad += delta
	if vida >= 0.0:
		if _vida_antes >= 0.0 and vida < _vida_antes - 0.5 and not ko and _edad > 0.6:       # recién aparecido, la vida se acomoda sola
			_golpeado((_vida_antes - vida) / maxf(1.0, vida_max))
		_vida_antes = vida
	# cómo terminó la pelea
	var p := en_pelea()
	var queda := vida / maxf(1.0, vida_max)
	if p and not _en_pelea_antes:
		_vida_pelea = queda
		_vida_minima = queda
	elif p:
		_vida_minima = minf(_vida_minima, queda)
	elif _en_pelea_antes and not ko and vida > 0.0 and _pendientes.is_empty() and _vida_pelea - _vida_minima > 0.35:
		_pendientes = [["Enojo", _reloj + 5.0]]
	_en_pelea_antes = p
	_flash = maxf(0.0, _flash - delta * 5.5)
	_sacudon = _sacudon.lerp(Vector3.ZERO, 1.0 - exp(-9.0 * delta))
	for m in _mats:
		m.set_shader_parameter("flash_blanco", _flash)
	# la hoja se enciende mientras prepara el golpe
	if _mat_arma != null and _calidad < 3:
		var b := 0.0
		if _estelas.has(_clip) and _que == GOLPE:
			var v: Array = _estelas[_clip]
			b = smoothstep(0.0, float(v[0][0]), _t) * (1.0 - smoothstep(float(v[-1][1]), float(v[-1][1]) + 0.25, _t)) * 1.5
		elif _sale.has(_clip) and _que == GOLPE:           # el bastón, mientras junta la magia
			b = smoothstep(0.0, float(_sale[_clip]), _t) * (1.0 - smoothstep(float(_sale[_clip]) + 0.05, float(_sale[_clip]) + 0.40, _t)) * 1.5
		_mat_arma.set_shader_parameter("brillo_extra", b + 0.8 * _fuego)
	# la furia
	var meta := 1.0 if _reloj < _furia_hasta and not ko else 0.0
	var calor := maxf(0.42 * _fuego, _animo * (0.8 + 0.2 * sin(_reloj * 6.0)) if _reloj < _animo_hasta and not ko else 0.0)
	if calor != _calor:
		_calor = move_toward(_calor, calor, delta * 1.2)
		for m in _mats:
			m.set_shader_parameter("calor", _calor)
	var nieve := _nieve_meta if _reloj < _nieve_hasta and not ko else 0.0
	if nieve > 0.0 and _nieve_cae.is_valid():
		nieve *= _nieve_de_escudo()
	if nieve != _nevado:
		_nevado = move_toward(_nevado, nieve, delta * (1.6 if nieve > _nevado else 1.1))
		for m in _mats:
			m.set_shader_parameter("nevado", _nevado)
	if _furia == null:
		return
	if meta != _fuego or meta > 0.0:
		_fuego = move_toward(_fuego, meta, delta * (4.5 if meta > 0.0 else 1.6))
		_furia.visible = _fuego > 0.01
		_mat_fuego.set_shader_parameter("fuerza", _fuego)
		if _fuego > 0.01 and _luz == null and _calidad < 2:
			_luz = OmniLight3D.new()
			_luz.light_color = Color(1.0, 0.52, 0.18) if not _d.has("brasas") else Yunta.ARDE.get(str(equipo.get("arma", "superior")), Yunta.ARDE["superior"])[4]
			_luz.omni_range = 4.0 * porte
			_luz.position = Vector3(0, 1.5, 0.1) * porte
			add_child(_luz)
		if _luz != null:
			_luz.light_energy = 1.5 * _fuego * (0.85 + 0.15 * sin(_reloj * 13.0) * sin(_reloj * 7.3))
			if _fuego <= 0.0:
				_luz.queue_free()
				_luz = null


# ------------------------------------------------------------------ cuando nadie lo apura

func _ocio(delta: float) -> void:
	var libre := not moviendo and not _en_aire and not montado and not en_pelea() and not preparando and not control and not ko and not _volando_de_un_golpe
	if not libre:
		if _modo_ocio == 2 and not moviendo and en_pelea():
			_modo_ocio = 0
			_hacer("Sorpresa", GESTO, 0.08)
		_modo_ocio = 0
		_quieto = 0.0
		_proxima = randf_range(6.0, 11.0)
		return
	_quieto += delta
	while not _pendientes.is_empty() and float(_pendientes[0][1]) < _reloj:
		_pendientes.pop_front()
	if not _pendientes.is_empty() and _quieto > 0.55:
		if str(_pendientes[0][0]) == "Baile":
			_bailar(1)
		else:
			_hacer(str(_pendientes[0][0]), GESTO, 0.16)
		_pendientes.pop_front()
		_proxima = _quieto + randf_range(7.0, 12.0)
		return
	if vida > 0.0 and vida < 0.25 * vida_max:
		return                                             # herido no está para gracias
	if _social(delta):
		return
	if _modo_ocio == 2:
		return
	if _quieto > 90.0:
		if _modo_ocio == 1:
			_hacer("Se_duerme", GESTO, 0.12)
			_modo_ocio = 2
		return
	if _modo_ocio == 0 and _quieto > 34.0:
		_hacer("Se_sienta", GESTO, 0.16)
		_modo_ocio = 1
		return
	if _modo_ocio == 0 and _quieto > _proxima:
		var hay := _gracias.duplicate()
		if not equipo.has("pantalones"):
			for g in _del_cinto.split(" "):
				hay.erase(g)
		if not con_arma:
			for g in _del_arma.split(" "):
				hay.erase(g)
		if not equipo.has("armadura"):
			for g in _del_pecho.split(" "):
				hay.erase(g)
		hay.erase(_ultima)
		_ultima = hay[randi() % hay.size()]
		_hacer(_ultima, GESTO, 0.18)
		_proxima = _quieto + randf_range(9.0, 15.0)


## Saluda al amigo que llega; si se queda al lado un buen rato, se pone mimoso.
func _social(delta: float) -> bool:
	_t_social += delta
	if _t_social < 0.7 or _quien == null or not is_inside_tree() or _quieto < 1.0 or _modo_ocio != 0:
		return false
	_t_social = 0.0
	for o in get_tree().get_nodes_in_group("aliado_combate") + get_tree().get_nodes_in_group("jugador"):
		if o == _quien or not o is Node3D or o.get("ko") == true or not o.is_visible_in_tree():
			continue
		var d: float = (o as Node3D).global_position.distance_to(global_position)
		var id: int = o.get_instance_id()
		if d > 6.0:
			if _saludados.has(id) and _reloj - float(_saludados[id][0]) > 90.0:
				_saludados.erase(id)
			continue
		if not _saludados.has(id) and d < 3.6:
			_saludados[id] = [_reloj, 0.0, false]
			_hacer("Saludo", GESTO, 0.16)
			return true
		if _saludados.has(id) and d < 2.2 and not bool(_saludados[id][2]):
			_saludados[id][1] = float(_saludados[id][1]) + 0.7
			if float(_saludados[id][1]) > 12.0:
				_saludados[id][2] = true
				_hacer("Carino", GESTO, 0.16)
				return true
	return false


# ------------------------------------------------------------------ retoques encima de la animación

func _torcer(hueso: String, eje: Vector3, ang: float) -> void:
	var i: int = _h[hueso]
	if i >= 0 and absf(ang) > 0.0005:
		_esq.set_bone_pose_rotation(i, Quaternion(eje, ang) * _esq.get_bone_pose_rotation(i))


func _escalar(hueso: String, s: Vector3) -> void:
	var i: int = _h[hueso]
	if i >= 0:
		_esq.set_bone_pose_scale(i, s)


## Lo que hace distinto el modelo de ojos que eligió (tonos.mirada en datos.json; los de siempre no traen nada de esto). cierra: cuánto gira el párpado respecto de las
## animaciones · abulta: cuánto se levanta al bajar, entre los dos giros de baja, para pasar por encima de una pupila con relieve · mira: cuánto se mueve la pupila · tope: hasta dónde crece la grande.
func _acomodar_ojo(l: String) -> void:
	_escalar("Parpado" + l, Vector3.ONE * _bulto(l))
	var i: int = _h["Parpado" + l]
	_esq.set_bone_pose_rotation(i, _parte(_esq.get_bone_pose_rotation(i), float(_ojo["cierra"])))
	i = _h["Pupila" + l]
	_esq.set_bone_pose_rotation(i, _parte(_esq.get_bone_pose_rotation(i), float(_ojo.get("mira", 1.0))))
	if _ojo.has("tope"):
		i = _h["PupilaG" + l]
		_esq.set_bone_pose_scale(i, _esq.get_bone_pose_scale(i).min(Vector3.ONE * float(_ojo["tope"])))


## Cuánto se levanta su párpado con lo que está bajado ahora.
func _bulto(l: String) -> float:
	if not _ojo.has("abulta"):
		return 1.0
	var q := _esq.get_bone_pose_rotation(_h["Parpado" + l])
	if q.w < 0.0:
		q = -q
	var baja := rad_to_deg(2.0 * atan2(Vector3(q.x, q.y, q.z).dot(_v(_d["ojos"][l]["lado"])), q.w))
	return lerpf(1.0, float(_ojo["abulta"]), smoothstep(float(_ojo["baja"][0]), float(_ojo["baja"][1]), baja))


## Una fracción, o un poco más, del mismo giro.
static func _parte(q: Quaternion, k: float) -> Quaternion:
	q = q.normalized()
	if q.w < 0.0:
		q = -q
	var a := q.get_angle()
	return q if a < 0.0005 else Quaternion(q.get_axis().normalized(), a * k)


## Los ojos y la boca elegidos, las pupilas según la luz, hacia dónde mira y la sacudida de un golpe.
func _retoques(dt: float) -> void:
	var expresa := 0.25 if _clip in _con_cara else (0.45 if _que == GOLPE else 1.0)
	var ojos := int(cara.get("ojos", 0))
	var boca := int(cara.get("boca", 0))
	var baja := 0.0                                        # párpado de arriba
	var sube := 0.0                                        # el de abajo
	var cena := 0.0                                        # ceño, grados
	var pup := 0.0
	match ojos:
		1:
			baja = -0.12
			cena = -6.0
			pup = 0.62
		2:
			baja = 0.10
			sube = 0.40
			cena = 5.0
		3:
			baja = 0.34
			cena = -7.0
		4:
			baja = 0.13
			cena = 14.0
		5:
			sube = 0.75
			cena = -8.0
	_pup = lerpf(_pup, maxf(pup, _oscuro() * 0.85) if _que != GOLPE else 0.0, 1.0 - exp(-4.0 * maxf(dt, 0.02)))
	for l in ["D", "I"]:
		var sg := 1.0 if l == "D" else -1.0
		var e: Dictionary = _d["ojos"][l]
		if absf(baja) > 0.001:
			_torcer("Parpado" + l, _v(e["lado"]), deg_to_rad(60.0 * baja * expresa))
		if absf(cena) > 0.001:
			_torcer("Parpado" + l, _v(e["n"]), deg_to_rad(sg * cena * expresa))
			_torcer("Ceja" + l, _v(e["n"]), deg_to_rad(sg * cena * 0.8 * expresa))
		if sube > 0.001:
			_torcer("ParpadoB" + l, _v(e["lado"]), deg_to_rad(-26.0 * sube * expresa))
		if _pup > 0.02 and _esq.get_bone_pose_scale(_h["PupilaG" + l]).x < _pup:
			_escalar("PupilaG" + l, Vector3.ONE * _pup)
		if _ojo.has("cierra"):
			_acomodar_ojo(l)
		if boca == 1:
			_torcer("Comisura" + l, _v(_d["comisura"][l]), deg_to_rad(sg * 11.0 * expresa))
		elif boca == 4:
			_torcer("Comisura" + l, _v(_d["comisura"][l]), deg_to_rad(-sg * 34.0 * expresa))
		elif boca == 2:
			_escalar("Colmillo" + l, Vector3(1.12, lerpf(_esq.get_bone_pose_scale(_h["Colmillo" + l]).y, 1.08, expresa), 1.12))
	if boca == 5 or boca == 3:
		_torcer("Mandibula", Vector3.RIGHT, deg_to_rad((12.0 if boca == 5 else 7.0) * expresa))
	if boca == 3 and expresa > 0.4:
		var i: int = _h["Lengua1"]
		_esq.set_bone_pose_position(_h["Lengua0"], _esq.get_bone_pose_position(_h["Lengua0"]) + Vector3(0.0, 0.0, 0.085))
		_esq.set_bone_pose_rotation(i, Quaternion(Vector3.RIGHT, 0.75) * _esq.get_bone_pose_rotation(i))
	# hacia dónde mira
	var meta := Vector2.ZERO
	if enemigo_cerca != null and is_instance_valid(enemigo_cerca) and (_que == NADA or _que == GOLPE) and not ko:
		var hacia := to_local(enemigo_cerca.global_position + Vector3(0, 0.9, 0)) - Vector3(0, 1.35 * porte, 0)
		var a := atan2(hacia.x, hacia.z)
		if absf(a) < 1.9:
			meta = Vector2(clampf(a, -0.95, 0.95), clampf(-atan2(hacia.y, Vector2(hacia.x, hacia.z).length()), -0.35, 0.40))
			if _que == GOLPE:
				meta *= 0.35
	_mirada = _mirada.lerp(meta, 1.0 - exp(-7.0 * dt))
	if _mirada.length() > 0.01:
		var arriba := _esq.get_bone_global_pose(_h["Torso"]).basis.inverse() * Vector3.UP
		_torcer("Cuello", arriba.normalized(), _mirada.x * 0.42)
		var arriba2 := _esq.get_bone_global_pose(_h["Cuello"]).basis.inverse() * Vector3.UP
		_torcer("Cabeza", arriba2.normalized(), _mirada.x * 0.58)
		var lado := _esq.get_bone_global_pose(_h["Cuello"]).basis.inverse() * Vector3(cos(_mirada.x), 0, -sin(_mirada.x))
		_torcer("Cabeza", lado.normalized(), _mirada.y)
	if _sacudon.length() > 0.004:
		_torcer("Torso", Vector3.RIGHT, _sacudon.x)
		_torcer("Torso", Vector3.UP, _sacudon.y)
		_torcer("Cabeza", Vector3.RIGHT, _sacudon.x * 0.7)
		_torcer("Cabeza", Vector3.BACK, _sacudon.z)
	# las alas del legendario
	if str(equipo.get("armadura", "")) == "legendario":
		var abre := 0.75 if _en_aire else (0.42 if not moviendo else 0.50)      # en alto: que no se crucen con la cola
		var w := sin(_reloj * (9.0 if _en_aire else (5.0 if moviendo else 1.7)))
		for l in ["D", "I"]:
			var sg := 1.0 if l == "D" else -1.0
			_torcer("Ala" + l, Vector3.BACK, sg * _alas * (abre + 0.10 * w * (2.2 if _en_aire else 1.0)))
			_torcer("AlaP" + l, Vector3.BACK, sg * _alas * (abre * 0.8 + 0.12 * sin(_reloj * (9.0 if _en_aire else 1.7) - 0.7)))


## 0 de día, 1 de noche: con poca luz las pupilas se le ponen redondas.
func _oscuro() -> float:
	return clampf(1.0 - 1.6 * float(Engine.get_meta("dia", 1.0)), 0.0, 1.0) if _quien != null else 0.0


func _pasar_estela(dt: float) -> void:
	if _estelas.is_empty() or _tajos:                        # el arco no deja estela; y el que dibuja sus propios tajos, tampoco
		_estela.visible = false
		return
	var pega := false
	var otra := false
	if con_arma and _que == GOLPE and _estelas.has(_clip) and _calidad < 3 and _tam > 0.05:
		for v: Array in _estelas[_clip]:
			if _t >= float(v[0]) and _t <= float(v[1]):
				if v.size() > 2:
					otra = true
				else:
					pega = true
	if otra and _estela2 == null:
		_estela2 = Estela.new()
		add_child(_estela2)
	if _estela2 != null and (otra or _estela2.visible):
		var h: Dictionary = _d["hacha2"]
		_estela2.color = _estela.color
		_estela2.paso(lugar("Hacha2"), _v(h["eje"]), float(h["desde"]), float(h["punta"]), otra, dt)
	if pega or _estela.visible:
		_estela.paso(_tr_hoja(), _v(_hoja["eje"]), float(_hoja["desde"]) * (1.9 if clase == "" or _suya.is_empty() else 1.0), float(_hoja["punta"]), pega, dt)


# ------------------------------------------------------------------ dibujo y sonido

func _elegir_nivel() -> void:
	if not is_inside_tree():
		return
	var cam := get_viewport().get_camera_3d()
	_se_ve = is_visible_in_tree()
	if cam != null:
		var p := global_position + Vector3(0, 0.95 * porte, 0)
		if cam.projection == Camera3D.PROJECTION_ORTHOGONAL:
			_tam = _alto * porte * global_basis.get_scale().y / cam.size
		else:
			_tam = _alto * porte * global_basis.get_scale().y / maxf(0.1, 2.0 * cam.global_position.distance_to(p) * tan(deg_to_rad(cam.fov) * 0.5))
		_se_ve = _se_ve and (cam.is_position_in_frustum(p) or cam.is_position_in_frustum(global_position) or cam.is_position_in_frustum(p + Vector3(0, 1.0, 0)))
	_poner_nivel(0 if _tam > float(PIEL_ENTERA[_calidad]) else (1 if _tam > float(PIEL_MEDIA[_calidad]) else 2))


func _poner_nivel(n: int) -> void:
	if n == _nivel:
		return
	_nivel = n
	_mostrar()


func _mostrar() -> void:
	for i in 3:
		for k in _mallas[i]:
			(_mallas[i][k] as MeshInstance3D).visible = i == _nivel and not _apagadas.has(k) and not _otro_modo.has(k)
	if _efectos != null:
		_efectos.visible = _clip in _con_efectos and _nivel < 2


func _sonar_clip() -> void:
	if not is_inside_tree():
		return
	if moviendo and suelo and not montado and _base in ["Correr", "Caminar", "Correr_libre", "Caminar_libre"] and (_clip == _base or _piernas):
		var largo := float(_info[_base]["t"])
		var u := fmod((_ap2.current_animation_position if _piernas and _ap2.is_playing() else _t) / largo, 1.0) * 2.0      # dos pisadas por ciclo
		if floorf(u) != floorf(_u_paso) and _quien != null and _quien.has_method("pisar"):
			_quien.pisar()
		_u_paso = u
	if not _suena.has(_clip) or (_quien == null and not is_visible_in_tree()):
		return
	var t0 := fmod(maxf(0.0, _t0), _fin) if _clip == _base and _fin > 0.0 else _t0      # lo que hace todo el rato vuelve a sonar en cada vuelta (dormido, ronca)
	var t1 := t0 + _t - _t0
	for s in _suena[_clip]:
		if t0 < float(s[1]) and t1 >= float(s[1]) and (s.size() < 3 or randf() < float(s[2])):
			var cam := get_viewport().get_camera_3d()
			if cam == null or cam.global_position.distance_to(global_position) < 24.0:
				Son.ef(str(s[0]), global_position + Vector3(0, 1.3 * porte, 0), 0.0 if es_mio or s[0] in ["mc_rugido", "mc_furia", "mc_grito", "mh_bufido", "mh_furia", "mh_llamado", "mt_toc", "mt_aullido", "mt_montana", "mt_bastion", "mt_avalancha",
						"gr_aullido", "gr_totem", "gr_tronco", "gr_tormenta", "gr_bosque", "gr_alto"] else -4.0, 1.0, 0.03)
