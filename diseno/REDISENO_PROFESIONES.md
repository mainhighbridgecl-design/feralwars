# Feral Wars — Rediseño de profesiones

Diseño acordado con Roberto Riveros, 30 de diciembre de 2026. Este documento reúne las decisiones y las propuestas numéricas de la revisión. Los valores son iniciales y deben validarse en juego. El catálogo activo debe migrarse junto con el cliente, el servidor, el equipo, las animaciones y las pruebas. La inclusión de una habilidad en este documento no indica que esté implementada.

## Reglas comunes

- Tres ramas por profesión, cinco activas por rama (la última definitiva), pasivas y mejoras. Conservar los identificadores internos de clases, personajes, equipo y progreso. Migrar rangos y devolver puntos de nodos eliminados.
- Guerrero: Mandoble, Espada y escudo y Dos espadas requieren equipar su arma correspondiente. Asesino: Dagas y Garras exigen sus armas, Sombras admite ambas. No cambiar automáticamente el equipo para saltarse la condición. Validar también en el servidor.
- Las habilidades escalan con las estadísticas y el poder propios del personaje, con coeficientes visibles. Daño físico de cuerpo a cuerpo con Fuerza/poder físico; arco con Destreza/poder físico; magia con Inteligencia/poder mágico; curas con Inteligencia; escudos y daño de vitalidad cuando se indique con Vitalidad/vida máxima. Evitar sumar dos veces una estadística que ya esté incluida en el poder.
- Ejemplo de Sanación: 25% de vida máxima del objetivo + 1,5 × Inteligencia del Clérigo; coeficiente inicial. Los valores de daño en % se refieren al poder de la habilidad, no al porcentaje de vida del enemigo salvo indicación expresa.
- Conservar el casteo ligado a Destreza. Mantener las animaciones sincronizadas con el impacto. Las nuevas artes y animaciones requieren revisión visual posterior.
- Las propuestas numéricas se ajustan mediante pruebas de PvE/PvP, incluidos límites de controles, críticos, frecuencia de impactos y habilidades definitivas.

### Afinidades elementales

Agua incluye hielo. Naturaleza incluye viento y tierra. Electricidad y Fuego son independientes. Ciclo: Agua > Fuego > Naturaleza > Electricidad > Agua.

| Ataque | Congelado (Agua) | Petrificado (Naturaleza) | Quemado (Fuego) | Electrificado (Electricidad) |
|---|---:|---:|---:|---:|
| Agua/Hielo | 100% | 100% | 200% | 50% |
| Fuego | 50% | 200% | 100% | 100% |
| Naturaleza/Viento/Tierra | 100% | 100% | 50% | 200% |
| Electricidad | 200% | 50% | 100% | 100% |
| Físico neutro | 100% | 100% | 100% | 100% |

Paralizado y Electrificado se fusionan bajo el nombre Electrificado. Al realizar un ataque básico o una habilidad ofensiva, el afectado tiene 20% de probabilidad de autoaturdirse 0,5 s. Propuesta: 5 s de electrificación, una tirada por lanzamiento aun con múltiples impactos e intervalo mínimo de 1 s entre autoaturdimientos. No aplicar bonificación de estado si un jefe resiste el estado. Se busca que las combinaciones funcionen también en PvP. Un único elemento temporal a la vez: en PvE se usa el último estado elemental aplicado y aún vigente; si expira o se limpia, se usa el anterior que siga activo, o el elemento innato. No se acumulan multiplicadores. La matriz PvE ya está integrada para el cálculo de básicos mágicos y habilidades; PvP y la fusión funcional de Paralizado/Electrificado siguen pendientes. Luz y Oscuridad se conservan aparte hasta que se defina expresamente su tratamiento.

## Gatos

### Guerrero — Maine Coon (guerrero)

| Rama | Orden | Habilidad | Mecánica |
|---|---:|---|---|
| Mandoble | 1 | Tajo giratorio | 220% en 360°. |
| Mandoble | 2 | Golpe partidor | 300%, derribo y −20% defensa 5 s. |
| Mandoble | 3 | Embestida del león | Deslizamiento y corte ascendente 250%, eleva enemigos. |
| Mandoble | 4 | Verdugo | 350%, +50% contra objetivos bajo 25% vida. |
| Mandoble | 5 | Corte del rey | Dos cortes proyectiles de Fuego en X, 250% cada uno, perforantes. |
| Espada y escudo | 1 | Golpe de escudo | 120%, aturde 1,5 s. |
| Espada y escudo | 2 | Desafío del león | Provoca 5 s y +20% defensa. |
| Espada y escudo | 3 | Muro de acero | Reduce 65% daño frontal 4 s. |
| Espada y escudo | 4 | Represalia | Bloquea siguiente ataque y contraataca 200%. |
| Espada y escudo | 5 | Bastión del rey | 8 s, reduce daño 50%, más amenaza y 2% vida/s. |
| Dos espadas | 1 | Tajo gemelo | 2×80%. |
| Dos espadas | 2 | Danza de acero | 6×45%, críticos reducen el enfriamiento. |
| Dos espadas | 3 | Paso depredador | Deslizamiento y dos cortes cruzados 2×100%. |
| Dos espadas | 4 | Frenesí felino | +40% velocidad ataque y +15 puntos de crítico 8 s. |
| Dos espadas | 5 | Danza del rey | 12×55% alrededor, cada impacto puede ser crítico. |

Mandoble: daño por golpe muy alto y velocidad baja; Fuerza del león (+20% daño, +25% daño crítico, menor velocidad), Mandoble afilado, Fuerza devastadora (área). Espada y escudo: velocidad/daño medios y defensa alta; Guardia del león (+20% prob. bloqueo, +15% defensa), Escudo reforzado, Coraza del león (vida). Dos espadas: velocidad alta, daño por golpe menor, críticos frecuentes; Instinto depredador (+25% velocidad, +10 puntos crítico), Filos gemelos, Sed de combate (velocidad por crítico con límite).

### Samurái — Bobtail japonés (samurai)

| Rama | Orden | Habilidad | Mecánica |
|---|---:|---|---|
| Katana | 1 | Tajo del cerezo | Dos cortes 2×90%. |
| Katana | 2 | Corte creciente | 180% en 360°. |
| Katana | 3 | Paso de la luna | Deslizamiento perforante 220%. |
| Katana | 4 | Danza de los mil filos | Seis cortes 6×55%. |
| Katana | 5 | Tormenta de cerezos | 8×65% y remate al envainar 180%. |
| Guardia | 1 | Desafío del samurái | Provoca 5 s y +25% defensa. |
| Guardia | 2 | Guardia de acero | Reduce daño 65% 3 s. |
| Guardia | 3 | Postura de la montaña | +35% defensa 8 s, inmunidad empuje/derribo. |
| Guardia | 4 | Juramento del protector | Intercepta 50% daño de un aliado 6 s. |
| Guardia | 5 | Fortaleza del Shogun | Reduce daño 50% 6 s, más amenaza e inmunidad a controles de movimiento. |
| Ki | 1 | Paso fugaz | Avanza 6 bloques, elimina ralentización. |
| Ki | 2 | Grito de batalla | Aliados +15% daño y +10% movimiento 6 s. |
| Ki | 3 | Presión espiritual | Ralentiza enemigos 40% 4 s. |
| Ki | 4 | Sello del duelo | Marca 8 s, +15% daño recibido de aliados. |
| Ki | 5 | Dominio del Shogun | Área espiritual 8 s, bonifica daño, defensa y movimiento aliados. |

Katana: Filo afilado (+10 puntos crítico), Pétalos afilados, Maestría del filo (área). Guardia: Armadura ancestral (+15% vida, +10% defensa), Disciplina férrea, Voluntad inquebrantable (vida/resistencia estados). Ki: Flujo de Ki (CD utilidad), Paso de seda, Espíritu colectivo (duración buffs). Mantener katana en las tres ramas. Guardia es un tanque principal completamente defensivo. Visual futuro: pétalos y estelas rojas/rosadas, guardia azul con silueta espiritual acorazada, Ki espiritual.

### Mago — Esfinge (mago)

| Rama | Orden | Habilidad | Mecánica |
|---|---:|---|---|
| Fuego | 1 | Bola de fuego | 180% y explosión, casteo 0,6 s/CD4. |
| Fuego | 2 | Llamarada reveladora | 120% en 360°, revela e impide ocultarse 5 s, instantánea/CD12. |
| Fuego | 3 | Muro de llamas | 60% por impacto, 0,8 s/CD10. Impide paso de enemigos, quema y empuja; aliados y propio Mago pasan libremente. |
| Fuego | 4 | Torrente infernal | Cono mantenido al pulsar, máximo 6 s; 60% cada 0,5 s; coste 4% maná máximo/s; puede girar y moverse al 50%; quema; termina al soltar, sin maná o interrupción, CD15 desde final. |
| Fuego | 5 | Lluvia de meteoros | 8 meteoros en 6 s, 150% cada uno, 20% aturde, casteo 3 s/CD40. |
| Hielo | 1 | Sello glacial | Individual 100%, 65% congela 3 s, 0,8 s/CD8. |
| Hielo | 2 | Lanza de hielo | 180%, ralentiza 35%, 1 s/CD5. |
| Hielo | 3 | Prisión de hielo | Estasis personal 3 s, instantánea/CD45; invulnerable, no se mueve/ataca/castea/cura ni cancela. |
| Hielo | 4 | Nova congelante | 150%, 35% congela individualmente en área, 1 s/CD14. |
| Hielo | 5 | Ventisca | 12×55% durante 6 s, cada impacto 20% congela 3 s, 3 s/CD40. |
| Electricidad | 1 | Descarga eléctrica | 160%, 0,6 s/CD4. |
| Electricidad | 2 | Relámpago celestial | 5×60% y empuje, 1,5 s/CD10. |
| Electricidad | 3 | Paso relámpago | Teletransporte hasta 8 bloques, instantáneo/CD35. |
| Electricidad | 4 | Tormenta encadenada | 200% por objetivo, hasta 5, 1,5 s/CD15. |
| Electricidad | 5 | Cólera de los cielos | 10×80% durante 5 s, posible ceguera, 3 s/CD40. |

Fuego: Maestría ígnea +15%, Intensidad de llamas, Cataclismo. Hielo: Dominio glacial +10 puntos probabilidad congelar, Frío penetrante, Cristal eterno (revisar tras eliminar muro de hielo). Electricidad: Conducción elemental +15%, Potencia celestial, Sobrecarga. Bastón en las tres ramas.

### Arquero — Mau egipcio (arquero)

| Rama | Orden | Habilidad | Mecánica |
|---|---:|---|---|
| Puntería | 1 | Ataque triple | 3×85%. |
| Puntería | 2 | Disparo evasivo | 150%, dispara y retrocede 4 bloques, instantáneo/CD8, sin atravesar paredes. |
| Puntería | 3 | Abanico repelente | Empuja a todos los enemigos golpeados en cono. |
| Puntería | 4 | Disparo cargado | Hasta 320% según duración del botón. |
| Puntería | 5 | Lluvia de flechas | 100%/s en área durante 6 s. |
| Bestias | 1 | Invocar oso | Tanque, provocación, resistencia, protección. |
| Bestias | 2 | Invocar lobo | Daño, persecución, mordidas y sangrado. |
| Bestias | 3 | Invocar halcón | Aéreo, detección, ataques a distancia. |
| Bestias | 4 | Orden de ataque | Especial de la bestia activa. |
| Bestias | 5 | Instinto salvaje | Potencia bestia durante 12 s. |
| Trampas | 1 | Trampa explosiva | 250% Fuego y quema. |
| Trampas | 2 | Trampa congelante | Área, probabilidad congelar. |
| Trampas | 3 | Trampa petrificante | Nube de Naturaleza, probabilidad petrificar. |
| Trampas | 4 | Trampa eléctrica | Área, probabilidad Electrificado. |
| Trampas | 5 | Campo de caza | Coloca varias trampas en área. |

Puntería: Ojo de águila (+3 bloques alcance), Manos veloces (+20% velocidad ataque), Dominio del arco (+2 Destreza/rango, hasta +10, como mejora de stat permanente). Flechas neutras y seleccionables Fuego, Agua/Hielo, Naturaleza, Electricidad, con posibilidad de aplicar estado correspondiente. Bestias: Vínculo salvaje +20% daño/vida, Adiestramiento (CD órdenes), Lealtad (regeneración fuera combate). Trampas: Maestro trampero (límite), Colocación rápida, Mecanismo oculto; colocar antes del combate.

Solo una bestia activa, sin límite de duración hasta morir, retirar o cambiarla. Cambio directo, la anterior se retira automáticamente si la nueva está disponible. Cada una tiene salud, estadísticas, órdenes atacar/seguir/quedarse/regresar. Conservar salud al retirar, no curar por reinvocar. Otras disponibles pueden invocarse durante CD de una bestia. CD muerte/relevo: oso 90/30 s, lobo 60/20 s, halcón 45/15 s. Especiales: oso Zarpazo sísmico (área, provoca y derriba); lobo Cacería sangrienta (embestida/mordidas/sangrado); halcón Picado del cazador (revela y marca).

### Clérigo — Angora (clerigo)

| Rama | Orden | Habilidad | Mecánica |
|---|---:|---|---|
| Bendiciones | 1 | Bendición divina | +15% Fuerza/Inteligencia/Destreza 120 s. |
| Bendiciones | 2 | Gracia celestial | +15% Agilidad/movimiento 120 s. |
| Bendiciones | 3 | Espíritu de batalla | +20% daño físico/mágico 60 s. |
| Bendiciones | 4 | Gloria sagrada | +15 puntos crítico, resistencia estados 60 s. |
| Bendiciones | 5 | Consagración del ejército | Aliados +20% daño/defensa, +15% velocidad ataque 12 s. |
| Curación | 1 | Sanación | 25% de vida máx. objetivo + 1,5×INT del Clérigo (coeficiente propuesto). |
| Curación | 2 | Barrera de la fe | Escudo por INT, se agota al límite de absorción o quinto impacto. |
| Curación | 3 | Santuario | Campo de curación grupal 6 s, 5% vida/s + escalado INT. |
| Curación | 4 | Purificación divina | Limpia estados negativos. Propuesta; alternativa Manto celestial (40% reducción daño). |
| Curación | 5 | Resurrección | Aliado KO revive 50% vida/maná. |
| Combate | 1 | Rayo sagrado | 250% mágico individual. |
| Combate | 2 | Impacto consagrado | 220% físico y empuje. |
| Combate | 3 | Furia del Devoto | 10 s, +30% daño físico, +20% mágico, +20% velocidad ataque, +40 puntos crítico; instantáneo/CD30 propuesto. |
| Combate | 4 | Estallido divino | 240% mágico alrededor, posible ceguera. |
| Combate | 5 | Juicio celestial | Seis impactos mágicos de 90% en área. |

Dopas distintas acumulables; iguales renuevan duración sin duplicar efecto. Bendiciones: Devoción (duración +20%), Bendiciones superiores, Fe inagotable (coste maná). Curación: Maestría curativa +20%, Oración profunda (casteo), Misericordia divina (curar bajo 30%). Combate: Guerrero de la fe (+15% daño físico/mágico), Arma consagrada (básicos físicos), Fanatismo (velocidad/crítico). Combate físico escala poder físico y mágico INT; mantener bastón disponible, adaptar modalidad de básicos físicos. La curación mayor y regeneración divina se retiran.

### Asesino — Bombay (ladron)

| Rama | Orden | Habilidad | Mecánica |
|---|---:|---|---|
| Dagas | 1 | Corte gemelo | 2×90%. |
| Dagas | 2 | Puñalada traicionera | 180% frontal/270% espalda. |
| Dagas | 3 | Abanico tóxico | Cinco cortes venenosos frontales en abanico, pueden envenenar. |
| Dagas | 4 | Frenesí asesino | +30% velocidad ataque, +25 puntos crítico 8 s. |
| Dagas | 5 | Danza mortal | 12×50%, críticos posibles. |
| Garras | 1 | Zarpazo triple | 210%. |
| Garras | 2 | Desgarro profundo | 280%, sangrado y −15% defensa 5 s. |
| Garras | 3 | Garra sónica | 8×65% a uno, posible aturdimiento final. |
| Garras | 4 | Filo depredador | +25% daño físico, +30% daño crítico, ignora 20% defensa 8 s. |
| Garras | 5 | Descuartizamiento | X de garras, 500%, aumenta contra poca vida. |
| Sombras | 1 | Bomba de humo | Ciega y facilita escapar. |
| Sombras | 2 | Sigilo | Invisible hasta atacar, recibir daño o ser revelado. |
| Sombras | 3 | Paso sombrío | Teletransporte detrás del objetivo. |
| Sombras | 4 | Ancla sombría | Marca posición 6 s y permite regresar al reactivar, CD25. |
| Sombras | 5 | Marca del verdugo | Marca enemigo 6 s, impacto al finalizar de 30% del daño propio infligido al marcado, CD40. |

Dagas veloces, Garras tres cuchillas por mano, menos velocidad y más daño. Sombras con ambas armas. Dagas: Doble ataque, Dagas afiladas, Agilidad felina. Garras: Garras afiladas, Depredador, Herida abierta (sangrado). Sombras: Emboscada (+50% primer golpe desde sigilo), Presencia oculta, Reflejos felinos. Se retiran rama Venenos, Sello del silencio y Mil sombras.

### Monje — Siamés (monje)

| Rama | Orden | Habilidad | Mecánica |
|---|---:|---|---|
| Artes marciales | 1 | Puño resonante | Proyectil 100%, marca 3 s, reactivar se acerca y patea 180%. |
| Artes marciales | 2 | Combo marcial | Tres puños, codazo y rodillazo 5×60%. |
| Artes marciales | 3 | Patada ascendente | 220%, levanta 1 s. |
| Artes marciales | 4 | Palma destructora | 250%, ignora 35% defensa. |
| Artes marciales | 5 | Puño del juicio absoluto | Consume todo maná restante, daño físico 300% + 7×porcentaje de maná, hasta 1000%; mínimo maná/CD alto pendientes. |
| Disciplina | 1 | Meditación | Recupera 30% vida/maná en 2 s. |
| Disciplina | 2 | Cuerpo de hierro | Reduce daño 45% 5 s. |
| Disciplina | 3 | Espíritu de combate | +25% físico, +20% mágico, +20% velocidad ataque 10 s. |
| Disciplina | 4 | Paso celestial | +30% movimiento, +25% esquiva 6 s. |
| Disciplina | 5 | Mente inquebrantable | Limpia estados negativos propios, inmunidad 5 s, activable bajo controles, CD45, sin bonus ofensivo. |
| Dominio elemental | 1 | Dragón de fuego | 250% mágico Fuego, quemadura. |
| Dominio elemental | 2 | Dragón de hielo | 220% mágico Agua, prob. congela. |
| Dominio elemental | 3 | Palma de la tierra | 220% mágico Naturaleza, prob. petrifica. |
| Dominio elemental | 4 | Dragón del trueno | 250% mágico Electricidad, prob. electrifica. |
| Dominio elemental | 5 | Convergencia de los cuatro dragones | Hielo → Electricidad → Naturaleza → Fuego, daño mágico y prob. estados. |

Artes marciales: mantener potencia de combos y artes sin armas (pasivas por definir para este árbol). Disciplina: Cuerpo templado +10% vida/defensa, Respiración profunda (Meditación), Mente y cuerpo (duración). Dominio elemental: Armonía elemental +15% daño elemental, Flujo espiritual (maná), Maestro de los elementos (prob. estados); escala INT. Referencia visual futura: dragones propios de Pantera y Tigre Muay Thai de Feral Wars cuando estén disponibles.

## Perros

### Paladín — Mastín tibetano (tanque)

| Rama | Orden | Habilidad | Mecánica |
|---|---:|---|---|
| Escudo | 1 | Golpe de escudo | 140%, empuja y aturde 1 s. |
| Escudo | 2 | Provocación | Provoca 5 s, +20% defensa. |
| Escudo | 3 | Muralla impenetrable | Reduce 70% daño frontal 4 s. |
| Escudo | 4 | Escudo de represalia | Refleja 35% daño físico 6 s. |
| Escudo | 5 | Fortaleza sagrada | 8 s, bloqueos curan y aumentan resistencia. |
| Martillo | 1 | Mazazo sagrado | 180% físico. |
| Martillo | 2 | Golpe sísmico | 220% área y derribo. |
| Martillo | 3 | Martillo celestial | 280% proyectil y explosión. |
| Martillo | 4 | Mjölnir | 120% físico al lanzar, rayo 160% eléctrico y aturdimiento 1,5 s, 120% físico al regresar; alcance 8, CD18, reinicia CD si elimina con cualquiera de impactos. |
| Martillo | 5 | Juicio del templario | Cinco golpes; cada uno inflige 8% vida máx. Paladín como daño verdadero y cuesta 5% vida propia; detiene si no puede pagar, respeta invulnerabilidad, CD40. |
| Devoción | 1 | Luz protectora | Cura propio/aliado, escala INT/VIT. |
| Devoción | 2 | Devoción | Hasta 4 aliados, 50% daño transferido, 10 s. |
| Devoción | 3 | Refugio | Protege aliados detrás del escudo. |
| Devoción | 4 | Intervención celestial | Limpia estados de aliado, inmunidad a controles 3 s. |
| Devoción | 5 | Bastión divino | Barrera a cada aliado cercano equivalente a 20% vida máxima Paladín, 8 s. |

Maza o martillo de una mano + escudo, no lanza. Escudo: Bloqueo experto, Escudo reforzado, Inamovible. Martillo: Martillo pesado, Impacto demoledor, Poder de la vitalidad; Mjölnir escala poder físico en ida/vuelta e INT en rayo. Devoción: Protector juramentado, Fe inquebrantable, Corazón sagrado. Se eliminan Sacrificio, Martillo de juicio, Juramento sagrado y Último sacrificio. La única habilidad que consume vida propia para daño verdadero es Juicio del templario.

### Berserker — Rottweiler (berserker)

Última propuesta presentada antes de la petición general de integración; sin una aprobación individual previa. Su diseño debe revisarse antes de activar valores definitivos.

| Rama | Orden | Habilidad | Mecánica |
|---|---:|---|---|
| Hachas | 1 | Hachazo doble | 2×110%. |
| Hachas | 2 | Desgarro brutal | 220% y sangrado acumulable. |
| Hachas | 3 | Hacha arrojadiza | 200% y ralentiza. |
| Hachas | 4 | Ciclón sangriento | Giro 3 s, daño continuo alrededor. |
| Hachas | 5 | Ejecución salvaje | 400%, doble contra menos de 25% vida. |
| Furia | 1 | Rugido salvaje | Genera 25 de Furia. |
| Furia | 2 | Salto furioso | 200% y derribo en área. |
| Furia | 3 | Rabia descontrolada | +35% físico y +15% daño recibido 8 s. |
| Furia | 4 | Frenesí | +45% velocidad ataque, +20% movimiento 8 s. |
| Furia | 5 | Furia primigenia | Consume Furia acumulada; 12 s, hasta +60% físico y +40% velocidad ataque. |
| Supervivencia | 1 | Sed de sangre | +20% robo de vida 8 s. |
| Supervivencia | 2 | Segundo aire | 25% vida máxima + escalado Vitalidad. |
| Supervivencia | 3 | Intimidación | Reduce daño enemigos cercanos 25% 5 s. |
| Supervivencia | 4 | Instinto de supervivencia | Reduce daño recibido 40% 5 s. |
| Supervivencia | 5 | Lucha hasta la muerte | No baja de 1 vida 6 s. |

Dos hachas. Furia 0–100 aumenta al atacar/recibir daño. Hachas: Hojas dentadas, Fuerza brutal, Verdugo. Furia: Sangre hirviente, Ira creciente, Instinto salvaje. Supervivencia: Duro de roer (+12% vida), Devorador (robo vida), Heridas de guerra (recuperación poca vida).

## Pendientes de revisión de diseño

Guardián, Ninja, Chamán, Brujo y Rastreador aún no se han rediseñado. Conservar sus habilidades actuales.
