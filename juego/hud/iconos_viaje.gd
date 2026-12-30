extends RefCounted
## Los iconos se rasterizan una sola vez y se conservan en Progresion por objeto.
const DIBUJOS := {
	"lentes": """
		<path fill="#bd7641" d="M5 28L13 14L23 13L11 34H53L41 13L51 14L59 28V38H5Z"/>
		<path fill="#ffcc66" d="M4 23H25L32 27L39 23H60L58 40L51 47H39L33 40V34H31V40L25 47H13L6 40Z"/>
		<path fill="#168299" d="M10 28H24L26 33V39L22 42H15L11 38ZM54 28H40L38 33V39L42 42H49L53 38Z"/>
		<path stroke="#a3fffb" d="M15 36L20 31M43 36L48 31"/>
	""",
	"boca": """
		<path fill="none" stroke-width="6" d="M7 52Q31 47 48 18"/>
		<path stroke="#ffca68" d="M7 52Q31 47 48 18"/>
		<path fill="#66b184" d="M21 46Q9 35 13 21Q25 31 21 46ZM27 43Q45 40 52 49Q37 53 27 43Z"/>
		<path fill="#ffc552" d="M33 36Q22 28 30 16Q37 20 37 29Q36 14 43 10L45 20Q47 6 58 6Q60 16 50 21L59 22Q56 30 43 29Q50 28 53 33Q44 40 33 36Z"/>
	""",
	"mochila": """
		<rect x="21" y="5" width="22" height="15" rx="6" fill="#d48646"/>
		<rect x="7" y="17" width="50" height="40" rx="9" fill="#844937"/>
		<rect x="14" y="12" width="36" height="46" rx="6" fill="#d58243"/>
		<path fill="#227481" d="M10 13H54V27L32 37L10 27Z"/>
		<path fill="#ffc155" d="M26 26H38V39H26ZM19 44H45V52H19Z"/>
		<path stroke="#8adaca" d="M16 18H47"/>
	""",
	"capa": """
		<path fill="#892845" d="M20 8H44L48 18L56 54L45 51L32 59L19 51L8 54L16 18Z"/>
		<path fill="#d8444c" d="M18 13L28 23L21 45L8 54ZM46 13L36 23L43 45L56 54Z"/>
		<path fill="#f8c55e" d="M17 9L32 16L47 9L50 18L32 26L14 18Z"/>
		<path fill="#76e7cf" d="M32 13L39 20L32 28L25 20Z"/>
		<path fill="none" stroke="#f1a552" d="M13 47L20 44L32 51L44 44L51 47"/>
	""",
	"guantes": """
		<path fill="#9f5737" d="M17 44L13 36L5 27L9 22L18 26L15 11L21 9L25 21L25 5L32 5L34 21L36 7L43 9L42 24L47 14L53 17L48 34L43 44Z"/>
		<path fill="#347a80" d="M13 42L45 39L48 54L14 58Z"/>
		<path fill="#ffbd5d" d="M20 28L39 25L41 33L22 36ZM24 42L34 41L35 56L25 57Z"/>
	""",
	"arma_izquierda": """
		<path fill="#a9dfed" d="M20 33L41 12L58 6L52 23L31 44Z"/>
		<path fill="#458197" d="M26 39L56 8L52 23L31 44Z"/>
		<path fill="#ac5341" d="M5 51L22 34L30 42L13 59Z"/>
		<path fill="#ffd373" d="M11 29L16 24L40 48L35 53ZM4 51L8 47L17 56L13 60Z"/>
		<path stroke="#f8ffff" d="M29 29L43 15"/>
	""",
	"talisman": """
		<path fill="none" stroke-width="6" d="M8 6L32 32L56 6"/>
		<path fill="none" stroke="#ffc75d" d="M8 6L32 32L56 6"/>
		<path fill="#ffae40" d="M32 15L38 26L53 21L47 34L57 41L43 44L44 57L32 50L20 57L21 44L7 41L17 34L11 21L26 26Z"/>
		<circle fill="#ec6639" cx="32" cy="37" r="11"/>
		<path fill="#fff0ab" stroke="none" d="M32 27L37 37L32 45L27 37Z"/>
	""",
}
const ANILLO := """
	<circle cx="32" cy="38" r="18" stroke-width="12" fill="none"/>
	<circle cx="32" cy="38" r="18" stroke-width="7" stroke="#ffba52" fill="none"/>
	<path fill="%s" d="M14 15L22 6H42L50 15L32 32Z"/>
	<path fill="#fff7ca" stroke="none" d="M21 15L26 9H36L29 15L32 24Z"/>
	<path stroke="#fff4a9" d="M16 35L16 41M41 52L46 47"/>
"""

static func crear(slot: String) -> Texture2D:
	var dibujo: String = DIBUJOS.get(slot, "")
	if slot in ["anillo_1", "anillo_2"]:
		dibujo = ANILLO % ("#f58a26" if slot == "anillo_1" else "#2ed6a3")
	if dibujo.is_empty():
		return null
	var svg := '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 64 64"><g stroke="#302239" stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round">%s</g></svg>' % dibujo
	var img := Image.new()
	if img.load_svg_from_string(svg) != OK:
		return null
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)
