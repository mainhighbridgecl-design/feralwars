# Feral Wars — Habilidades oficiales de las profesiones

Diseño aprobado por Roberto Riveros el 1 de enero de 2027, tras la revisión iniciada el 30 de diciembre de 2026. Este documento reúne los árboles oficiales y los parámetros numéricos iniciales de balance. Los valores son iniciales y deben validarse en juego. El catálogo activo debe migrarse junto con el cliente, el servidor, el equipo, las animaciones y las pruebas. La inclusión de una habilidad en este documento no indica que esté implementada.

## Reglas comunes

- Tres ramas por profesión, cinco activas por rama (la última definitiva), pasivas y mejoras. Conservar los identificadores internos de clases, personajes, equipo y progreso. Migrar rangos y devolver puntos de nodos eliminados.
- Guerrero: Mandoble, Espada y escudo y Dos espadas requieren equipar su arma correspondiente. Asesino: Dagas y Garras exigen sus armas, Sombras admite ambas. No cambiar automáticamente el equipo para saltarse la condición. Validar también en el servidor.
- Las habilidades escalan con las estadísticas y el poder propios del personaje, con coeficientes visibles. Daño físico de cuerpo a cuerpo con Fuerza/poder físico; arco con Destreza/poder físico; magia con Inteligencia/poder mágico; curas con Inteligencia; escudos y daño de vitalidad cuando se indique con Vitalidad/vida máxima. Evitar sumar dos veces una estadística que ya esté incluida en el poder.
- Ejemplo de Sanación: 25% de vida máxima del objetivo + 1,5 × Inteligencia del Clérigo; coeficiente inicial. Los valores de daño en % se refieren al poder de la habilidad, no al porcentaje de vida del enemigo salvo indicación expresa.
- Conservar el casteo ligado a Destreza. Mantener las animaciones sincronizadas con el impacto. Las nuevas artes y animaciones requieren revisión visual posterior.
- Las propuestas numéricas se ajustan mediante pruebas de PvE/PvP, incluidos límites de controles, críticos, frecuencia de impactos y habilidades definitivas.

### Escalado AD/AP por habilidad

- AD (poder físico de habilidad): misma curva de poder ya existente, con Fuerza para cuerpo a cuerpo y Destreza para Arqueros/Rastreadores. AP (poder mágico): misma curva con Inteligencia, independientemente de la profesión. Ambos incluyen equipo, nivel, cartas de poder y ajuste de clase. No son el daño del ataque básico.
- Daño antes de defensas = AD × coeficiente AD + AP × coeficiente AP; aplicar rango, críticos y multiplicadores después, una sola vez. Los porcentajes de los cuadros son coeficientes absolutos por impacto, no un segundo multiplicador. Ej.: 75% AD + 25% AP con 400 AD y 200 AP = 350 de daño base. El elemento no determina automáticamente si un golpe es físico o mágico.
- VMáx = vida máxima; INT y VIT son Inteligencia y Vitalidad totales. Sanación conserva el 25% de vida máxima más 1,5×INT, sin sumar el AP completo encima. Escudos, curas y bestias especifican de quién se toma la estadística. Los efectos de control, desplazamientos, inmunidades y porcentajes de dopas permanecen fijos; se permite escalado independiente de sus mejoras de rango. Reflejos, robo de vida y daño almacenado no vuelven a escalar.
- La base AD/AP está calculada en cliente y servidor. Para habilidades existentes sin coeficientes explícitos se conserva la fórmula de su profesión. Para un impacto nuevo se usa pct como multiplicador total y escala_ad/escala_ap como pesos relativos (p. ej. pct=200, escala_ad=0.75, escala_ap=0.25 da 150% AD + 50% AP). Las nuevas habilidades y el escalado de curas/escudos necesitan conectar sus mecánicas propias al catálogo cuando se implementen.
- Los valores nuevos sin porcentaje previamente acordado (incluidos daños de bestias, trampas de control, sangrado y cura por bloqueo) son propuestas de balance; la definitiva de Berserker sigue provisional. No se activa una habilidad no implementada por aparecer en esta tabla.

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

| Rama | Orden | Habilidad | Mecánica | Escalado |
|---|---:|---|---|---|
| Mandoble | 1 | Tajo giratorio | 220% en 360°. | 220% AD |
| Mandoble | 2 | Golpe partidor | 300%, derribo y −20% defensa 5 s. | 300% AD |
| Mandoble | 3 | Embestida del león | Deslizamiento y corte ascendente 250%, eleva enemigos. | 250% AD |
| Mandoble | 4 | Verdugo | 350%, +50% contra objetivos bajo 25% vida. | 350% AD; ejecución ×1,5 |
| Mandoble | 5 | Corte del rey | Dos cortes proyectiles de Fuego en X, 250% cada uno, perforantes. | 250% AD por corte (elemental) |
| Espada y escudo | 1 | Golpe de escudo | 120%, aturde 1,5 s. | 120% AD |
| Espada y escudo | 2 | Desafío del león | Provoca 5 s y +20% defensa. | Fijo |
| Espada y escudo | 3 | Muro de acero | Reduce 65% daño frontal 4 s. | Fijo |
| Espada y escudo | 4 | Represalia | Bloquea siguiente ataque y contraataca 200%. | 200% AD al contraatacar |
| Espada y escudo | 5 | Bastión del rey | 8 s, reduce daño 50%, más amenaza y 2% vida/s. | 2% VMáx/s; reducción fija |
| Dos espadas | 1 | Tajo gemelo | 2×80%. | 80% AD/golpe |
| Dos espadas | 2 | Danza de acero | 6×45%, críticos reducen el enfriamiento. | 45% AD/golpe |
| Dos espadas | 3 | Paso depredador | Deslizamiento y dos cortes cruzados 2×100%. | 100% AD/golpe |
| Dos espadas | 4 | Frenesí felino | +40% velocidad ataque y +15 puntos de crítico 8 s. | Fijo |
| Dos espadas | 5 | Danza del rey | 12×55% alrededor, cada impacto puede ser crítico. | 55% AD/golpe |

Mandoble: daño por golpe muy alto y velocidad baja; Fuerza del león (+20% daño, +25% daño crítico, menor velocidad), Mandoble afilado, Fuerza devastadora (área). Espada y escudo: velocidad/daño medios y defensa alta; Guardia del león (+20% prob. bloqueo, +15% defensa), Escudo reforzado, Coraza del león (vida). Dos espadas: velocidad alta, daño por golpe menor, críticos frecuentes; Instinto depredador (+25% velocidad, +10 puntos crítico), Filos gemelos, Sed de combate (velocidad por crítico con límite).

### Samurái — Bobtail japonés (samurai)

| Rama | Orden | Habilidad | Mecánica | Escalado |
|---|---:|---|---|---|
| Katana | 1 | Tajo del cerezo | Dos cortes 2×90%. | 90% AD/golpe |
| Katana | 2 | Corte creciente | 180% en 360°. | 180% AD |
| Katana | 3 | Paso de la luna | Deslizamiento perforante 220%. | 220% AD |
| Katana | 4 | Danza de los mil filos | Seis cortes 6×55%. | 55% AD/golpe |
| Katana | 5 | Tormenta de cerezos | 8×65% y remate al envainar 180%. | 65% AD/golpe + 180% AD remate |
| Guardia | 1 | Desafío del samurái | Provoca 5 s y +25% defensa. | Fijo |
| Guardia | 2 | Guardia de acero | Reduce daño 65% 3 s. | Fijo |
| Guardia | 3 | Postura de la montaña | +35% defensa 8 s, inmunidad empuje/derribo. | Fijo |
| Guardia | 4 | Juramento del protector | Intercepta 50% daño de un aliado 6 s. | 50% daño interceptado |
| Guardia | 5 | Fortaleza del Shogun | Reduce daño 50% 6 s, más amenaza e inmunidad a controles de movimiento. | Fijo |
| Ki | 1 | Paso fugaz | Avanza 6 bloques, elimina ralentización. | Fijo |
| Ki | 2 | Grito de batalla | Aliados +15% daño y +10% movimiento 6 s. | Fijo |
| Ki | 3 | Presión espiritual | Ralentiza enemigos 40% 4 s. | Fijo |
| Ki | 4 | Sello del duelo | Marca 8 s, +15% daño recibido de aliados. | Fijo |
| Ki | 5 | Dominio del Shogun | Área espiritual 8 s, bonifica daño, defensa y movimiento aliados. | Fijo |

Katana: Filo afilado (+10 puntos crítico), Pétalos afilados, Maestría del filo (área). Guardia: Armadura ancestral (+15% vida, +10% defensa), Disciplina férrea, Voluntad inquebrantable (vida/resistencia estados). Ki: Flujo de Ki (CD utilidad), Paso de seda, Espíritu colectivo (duración buffs). Mantener katana en las tres ramas. Guardia es un tanque principal completamente defensivo. Visual futuro: pétalos y estelas rojas/rosadas, guardia azul con silueta espiritual acorazada, Ki espiritual.

### Mago — Esfinge (mago)

| Rama | Orden | Habilidad | Mecánica | Escalado |
|---|---:|---|---|---|
| Fuego | 1 | Bola de fuego | 180% y explosión, casteo 0,6 s/CD4. | 180% AP |
| Fuego | 2 | Llamarada reveladora | 120% en 360°, revela e impide ocultarse 5 s, instantánea/CD12. | 120% AP |
| Fuego | 3 | Muro de llamas | 60% por impacto, 0,8 s/CD10. Impide paso de enemigos, quema y empuja; aliados y propio Mago pasan libremente. | 60% AP/impacto |
| Fuego | 4 | Torrente infernal | Cono mantenido al pulsar, máximo 6 s; 60% cada 0,5 s; coste 4% maná máximo/s; puede girar y moverse al 50%; quema; termina al soltar, sin maná o interrupción, CD15 desde final. | 60% AP/impacto |
| Fuego | 5 | Lluvia de meteoros | 8 meteoros en 6 s, 150% cada uno, 20% aturde, casteo 3 s/CD40. | 150% AP/meteoro |
| Hielo | 1 | Sello glacial | Individual 100%, 65% congela 3 s, 0,8 s/CD8. | 100% AP |
| Hielo | 2 | Lanza de hielo | 180%, ralentiza 35%, 1 s/CD5. | 180% AP |
| Hielo | 3 | Prisión de hielo | Estasis personal 3 s, instantánea/CD45; invulnerable, no se mueve/ataca/castea/cura ni cancela. | Fijo |
| Hielo | 4 | Nova congelante | 150%, 35% congela individualmente en área, 1 s/CD14. | 150% AP |
| Hielo | 5 | Ventisca | 12×55% durante 6 s, cada impacto 20% congela 3 s, 3 s/CD40. | 55% AP/impacto |
| Electricidad | 1 | Descarga eléctrica | 160%, 0,6 s/CD4. | 160% AP |
| Electricidad | 2 | Relámpago celestial | 5×60% y empuje, 1,5 s/CD10. | 60% AP/impacto |
| Electricidad | 3 | Paso relámpago | Teletransporte hasta 8 bloques, instantáneo/CD35. | Fijo |
| Electricidad | 4 | Tormenta encadenada | 200% por objetivo, hasta 5, 1,5 s/CD15. | 200% AP/objetivo |
| Electricidad | 5 | Cólera de los cielos | 10×80% durante 5 s, posible ceguera, 3 s/CD40. | 80% AP/impacto |

Fuego: Maestría ígnea (+15% daño de habilidades de fuego a rango 1), Cataclismo (quemadura extra de 30% AP en 3 s), Intensidad de llamas (-1 s CD del Muro por rango). Hielo: Dominio glacial (+10 puntos porcentuales al congelar con habilidades a rango 1), Frío penetrante (+10% de daño de Lanza por rango), Cristal eterno (-1 s CD de Prisión por rango). Electricidad: Conducción elemental (+15% daño de habilidades eléctricas a rango 1), Potencia celestial (+10% daño de Relámpago por rango), Sobrecarga (tras 5 hechizos, el siguiente gratis a rango 1). Las pasivas escalables usan la mejora por rango existente. Bastón en las tres ramas.

### Arquero — Mau egipcio (arquero)

| Rama | Orden | Habilidad | Mecánica | Escalado |
|---|---:|---|---|---|
| Puntería | 1 | Ataque triple | 3×85%. | 85% AD/flecha |
| Puntería | 2 | Disparo evasivo | 150%, dispara y retrocede 4 bloques, instantáneo/CD8, sin atravesar paredes. | 150% AD |
| Puntería | 3 | Abanico repelente | Empuja a todos los enemigos golpeados en cono. | 110% AD |
| Puntería | 4 | Disparo cargado | Hasta 320% según duración del botón. | hasta 320% AD |
| Puntería | 5 | Lluvia de flechas | 100%/s en área durante 6 s. | 100% AD/s |
| Bestias | 1 | Invocar oso | Tanque, provocación, resistencia, protección. | vida: 35% VMáx + 80% AD; zarpazo 45% AD |
| Bestias | 2 | Invocar lobo | Daño, persecución, mordidas y sangrado. | vida: 20% VMáx + 45% AD; mordida 75% AD |
| Bestias | 3 | Invocar halcón | Aéreo, detección, ataques a distancia. | vida: 15% VMáx + 35% AD; ataque 50% AD |
| Bestias | 4 | Orden de ataque | Especial de la bestia activa. | Oso 100% AD; lobo 150% AD; halcón 120% AD |
| Bestias | 5 | Instinto salvaje | Potencia bestia durante 12 s. | Fijo: multiplica atributos de la bestia |
| Trampas | 1 | Trampa explosiva | 250% Fuego y quema. | 175% AD + 75% AP |
| Trampas | 2 | Trampa congelante | Área, probabilidad congelar. | 50% AD + 70% AP |
| Trampas | 3 | Trampa petrificante | Nube de Naturaleza, probabilidad petrificar. | 50% AD + 70% AP |
| Trampas | 4 | Trampa eléctrica | Área, probabilidad Electrificado. | 50% AD + 70% AP |
| Trampas | 5 | Campo de caza | Coloca varias trampas en área. | Coeficiente de cada trampa, sin multiplicador adicional |

Puntería: Ojo de águila (+3 bloques alcance), Manos veloces (+20% velocidad ataque), Dominio del arco (+2 Destreza/rango, hasta +10, como mejora de stat permanente). Flechas neutras y seleccionables Fuego, Agua/Hielo, Naturaleza, Electricidad, con posibilidad de aplicar estado correspondiente. Bestias: Vínculo salvaje +20% daño/vida, Adiestramiento (CD órdenes), Lealtad (regeneración fuera combate). Trampas: Maestro trampero (límite), Colocación rápida, Mecanismo oculto; colocar antes del combate.

Solo una bestia activa, sin límite de duración hasta morir, retirar o cambiarla. Cambio directo, la anterior se retira automáticamente si la nueva está disponible. Cada una tiene salud, estadísticas, órdenes atacar/seguir/quedarse/regresar. Conservar salud al retirar, no curar por reinvocar. Otras disponibles pueden invocarse durante CD de una bestia. CD muerte/relevo: oso 90/30 s, lobo 60/20 s, halcón 45/15 s. Especiales: oso Zarpazo sísmico (área, provoca y derriba); lobo Cacería sangrienta (embestida/mordidas/sangrado); halcón Picado del cazador (revela y marca).


**Ficha estructurada del Arquero:** [ARQUERO.json](ARQUERO.json). Contiene sus tres ramas (15 activas, nueve pasivas), los coeficientes AD/AP y la información de las tres bestias. Es documentación de diseño, no un catálogo activo.

| Bestia | Vida máxima (VMáx y AD del Arquero) | Daño básico | Orden especial | CD muerte / relevo |
|---|---|---|---|---|
| Oso | 35% VMáx + 80% AD | 45% AD | Zarpazo sísmico: 100% AD, área, provoca y derriba | 90 / 30 s |
| Lobo | 20% VMáx + 45% AD | 75% AD | Cacería sangrienta: 150% AD base total, embestida, mordidas y sangrado | 60 / 20 s |
| Halcón | 15% VMáx + 35% AD | 50% AD | Picado del cazador: 120% AD, revela y marca | 45 / 15 s |

**Cambio de bestia:** comprobar primero que la nueva está disponible. Si no lo está, conservar la actual sin consumir recursos. Si lo está, retirar la anterior y comenzar únicamente su CD de relevo. La vida de cada una se conserva cuando se retira; morir inicia su CD de muerte y exige volver a invocarla una vez disponible. No se recupera vida por alternarlas. Orden de ataque usa el especial de la criatura presente; Instinto salvaje dura 12 s. Mantener por separado las órdenes de atacar, seguir, quedarse y regresar.

**Propuestas pendientes de aprobación:** aplicar el CD de relevo al retiro manual, conservar los CD y la vida entre mapas/reconexiones, retirar la criatura superviviente al KO del arquero y terminar Instinto salvaje al relevarla. Las probabilidades, mitigaciones, velocidades y duraciones que no se han acordado quedan pendientes de balance.

**Implementación parcial:** los cinco ataques de Puntería ya sustituyen los ataques originales conservando sus IDs y posiciones de aprendizaje. El árbol antiguo sigue disponible hasta integrar todas las Bestias y Trampas; se mantiene Salto atrás durante esta transición. Abanico repelente empuja 2 bloques, Ataque triple usa una flecha cada 0,18 s y Disparo evasivo se detiene ante obstáculos. Los enfriamientos existentes se mantienen salvo Ataque triple, ahora 4 s. Las pasivas y flechas elementales se implementarán con el árbol definitivo.

### Clérigo — Angora (clerigo)

| Rama | Orden | Habilidad | Mecánica | Escalado |
|---|---:|---|---|---|
| Bendiciones | 1 | Bendición divina | +15% Fuerza/Inteligencia/Destreza 120 s. | Fijo |
| Bendiciones | 2 | Gracia celestial | +15% Agilidad/movimiento 120 s. | Fijo |
| Bendiciones | 3 | Espíritu de batalla | +20% daño físico/mágico 60 s. | Fijo |
| Bendiciones | 4 | Gloria sagrada | +15 puntos crítico, resistencia estados 60 s. | Fijo |
| Bendiciones | 5 | Consagración del ejército | Aliados +20% daño/defensa, +15% velocidad ataque 12 s. | Fijo |
| Curación | 1 | Sanación | 25% de vida máx. objetivo + 1,5×INT del Clérigo (coeficiente propuesto). | 25% VMáx objetivo + 1,5 × INT |
| Curación | 2 | Barrera de la fe | Escudo por INT, se agota al límite de absorción o quinto impacto. | 120% AP + 5% VMáx propio (absorción) |
| Curación | 3 | Santuario | Campo de curación grupal 6 s, 5% vida/s + escalado INT. | 5% VMáx objetivo + 30% AP/s |
| Curación | 4 | Purificación divina | Limpia estados negativos. Propuesta; alternativa Manto celestial (40% reducción daño). | Fijo |
| Curación | 5 | Resurrección | Aliado KO revive 50% vida/maná. | Fijo |
| Combate | 1 | Rayo sagrado | 250% mágico individual. | 250% AP |
| Combate | 2 | Impacto consagrado | 220% físico y empuje. | 220% AD |
| Combate | 3 | Furia del Devoto | 10 s, +30% daño físico, +20% mágico, +20% velocidad ataque, +40 puntos crítico; instantáneo/CD30 propuesto. | Fijo |
| Combate | 4 | Estallido divino | 240% mágico alrededor, posible ceguera. | 240% AP |
| Combate | 5 | Juicio celestial | Seis impactos mágicos de 90% en área. | 90% AP/impacto |

Dopas distintas acumulables; iguales renuevan duración sin duplicar efecto. Bendiciones: Devoción (duración +20%), Bendiciones superiores, Fe inagotable (coste maná). Curación: Maestría curativa +20%, Oración profunda (casteo), Misericordia divina (curar bajo 30%). Combate: Guerrero de la fe (+15% daño físico/mágico), Arma consagrada (básicos físicos), Fanatismo (velocidad/crítico). Combate físico escala poder físico y mágico INT; mantener bastón disponible, adaptar modalidad de básicos físicos. La curación mayor y regeneración divina se retiran.

### Asesino — Bombay (ladron)

| Rama | Orden | Habilidad | Mecánica | Escalado |
|---|---:|---|---|---|
| Dagas | 1 | Corte gemelo | 2×90%. | 90% AD/golpe |
| Dagas | 2 | Puñalada traicionera | 180% frontal/270% espalda. | 180% AD (270% espalda) |
| Dagas | 3 | Abanico tóxico | Cinco cortes venenosos frontales en abanico, pueden envenenar. | 40% AD + 15% AP/corte |
| Dagas | 4 | Frenesí asesino | +30% velocidad ataque, +25 puntos crítico 8 s. | Fijo |
| Dagas | 5 | Danza mortal | 12×50%, críticos posibles. | 50% AD/golpe |
| Garras | 1 | Zarpazo triple | 210%. | 210% AD |
| Garras | 2 | Desgarro profundo | 280%, sangrado y −15% defensa 5 s. | 280% AD; sangrado 60% AD total |
| Garras | 3 | Garra sónica | 8×65% a uno, posible aturdimiento final. | 65% AD/golpe |
| Garras | 4 | Filo depredador | +25% daño físico, +30% daño crítico, ignora 20% defensa 8 s. | Fijo |
| Garras | 5 | Descuartizamiento | X de garras, 500%, aumenta contra poca vida. | 500% AD |
| Sombras | 1 | Bomba de humo | Ciega y facilita escapar. | Fijo |
| Sombras | 2 | Sigilo | Invisible hasta atacar, recibir daño o ser revelado. | Fijo |
| Sombras | 3 | Paso sombrío | Teletransporte detrás del objetivo. | Fijo |
| Sombras | 4 | Ancla sombría | Marca posición 6 s y permite regresar al reactivar, CD25. | Fijo |
| Sombras | 5 | Marca del verdugo | Marca enemigo 6 s, impacto al finalizar de 30% del daño propio infligido al marcado, CD40. | 30% daño real acumulado; sin doble escalado |

Dagas veloces, Garras tres cuchillas por mano, menos velocidad y más daño. Sombras con ambas armas. Dagas: Doble ataque, Dagas afiladas, Agilidad felina. Garras: Garras afiladas, Depredador, Herida abierta (sangrado). Sombras: Emboscada (+50% primer golpe desde sigilo), Presencia oculta, Reflejos felinos. Se retiran rama Venenos, Sello del silencio y Mil sombras.

### Monje — Siamés (monje)

| Rama | Orden | Habilidad | Mecánica | Escalado |
|---|---:|---|---|---|
| Artes marciales | 1 | Puño resonante | Proyectil 100%, marca 3 s, reactivar se acerca y patea 180%. | 100% AD + 180% AD en reactivación |
| Artes marciales | 2 | Combo marcial | Tres puños, codazo y rodillazo 5×60%. | 60% AD/golpe |
| Artes marciales | 3 | Patada ascendente | 220%, levanta 1 s. | 220% AD |
| Artes marciales | 4 | Palma destructora | 250%, ignora 35% defensa. | 250% AD |
| Artes marciales | 5 | Puño del juicio absoluto | Consume todo maná restante, daño físico 300% + 7×porcentaje de maná, hasta 1000%; mínimo maná/CD alto pendientes. | (300 + 7 × % maná restante) % AD; tope 1000% AD |
| Disciplina | 1 | Meditación | Recupera 30% vida/maná en 2 s. | 30% VMáx + 40% AP de vida; maná fijo 30% |
| Disciplina | 2 | Cuerpo de hierro | Reduce daño 45% 5 s. | Fijo |
| Disciplina | 3 | Espíritu de combate | +25% físico, +20% mágico, +20% velocidad ataque 10 s. | Fijo |
| Disciplina | 4 | Paso celestial | +30% movimiento, +25% esquiva 6 s. | Fijo |
| Disciplina | 5 | Mente inquebrantable | Limpia estados negativos propios, inmunidad 5 s, activable bajo controles, CD45, sin bonus ofensivo. | Fijo |
| Dominio elemental | 1 | Dragón de fuego | 250% mágico Fuego, quemadura. | 250% AP |
| Dominio elemental | 2 | Dragón de hielo | 220% mágico Agua, prob. congela. | 220% AP |
| Dominio elemental | 3 | Palma de la tierra | 220% mágico Naturaleza, prob. petrifica. | 220% AP |
| Dominio elemental | 4 | Dragón del trueno | 250% mágico Electricidad, prob. electrifica. | 250% AP |
| Dominio elemental | 5 | Convergencia de los cuatro dragones | Hielo → Electricidad → Naturaleza → Fuego, daño mágico y prob. estados. | 150% AP por dragón |

Artes marciales: mantener potencia de combos y artes sin armas (pasivas por definir para este árbol). Disciplina: Cuerpo templado +10% vida/defensa, Respiración profunda (Meditación), Mente y cuerpo (duración). Dominio elemental: Armonía elemental +15% daño elemental, Flujo espiritual (maná), Maestro de los elementos (prob. estados); escala INT. Referencia visual futura: dragones propios de Pantera y Tigre Muay Thai de Feral Wars cuando estén disponibles.

## Perros

### Paladín — Mastín tibetano (tanque)

| Rama | Orden | Habilidad | Mecánica | Escalado |
|---|---:|---|---|---|
| Escudo | 1 | Golpe de escudo | 140%, empuja y aturde 1 s. | 140% AD |
| Escudo | 2 | Provocación | Provoca 5 s, +20% defensa. | Fijo |
| Escudo | 3 | Muralla impenetrable | Reduce 70% daño frontal 4 s. | Fijo |
| Escudo | 4 | Escudo de represalia | Refleja 35% daño físico 6 s. | 35% del daño recibido, sin doble escalado |
| Escudo | 5 | Fortaleza sagrada | 8 s, bloqueos curan y aumentan resistencia. | 20% AP por bloqueo (cura; máximo 1/s) |
| Martillo | 1 | Mazazo sagrado | 180% físico. | 180% AD |
| Martillo | 2 | Golpe sísmico | 220% área y derribo. | 220% AD |
| Martillo | 3 | Martillo celestial | 280% proyectil y explosión. | 280% AD |
| Martillo | 4 | Mjölnir | 120% físico al lanzar, rayo 160% eléctrico y aturdimiento 1,5 s, 120% físico al regresar; alcance 8, CD18, reinicia CD si elimina con cualquiera de impactos. | 120% AD ida + 160% AP rayo + 120% AD vuelta |
| Martillo | 5 | Juicio del templario | Cinco golpes; cada uno inflige 8% vida máx. Paladín como daño verdadero y cuesta 5% vida propia; detiene si no puede pagar, respeta invulnerabilidad, CD40. | 8% VMáx propio por golpe (verdadero; sin AD/AP) |
| Devoción | 1 | Luz protectora | Cura propio/aliado, escala INT/VIT. | 10% VMáx objetivo + 70% AP + 0,5 × VIT |
| Devoción | 2 | Devoción | Hasta 4 aliados, 50% daño transferido, 10 s. | Fijo |
| Devoción | 3 | Refugio | Protege aliados detrás del escudo. | Fijo |
| Devoción | 4 | Intervención celestial | Limpia estados de aliado, inmunidad a controles 3 s. | Fijo |
| Devoción | 5 | Bastión divino | Barrera a cada aliado cercano equivalente a 20% vida máxima Paladín, 8 s. | 20% VMáx propio + 60% AP (escudo) |

Maza o martillo de una mano + escudo, no lanza. Escudo: Bloqueo experto, Escudo reforzado, Inamovible. Martillo: Martillo pesado, Impacto demoledor, Poder de la vitalidad; Mjölnir escala poder físico en ida/vuelta e INT en rayo. Devoción: Protector juramentado, Fe inquebrantable, Corazón sagrado. Se eliminan Sacrificio, Martillo de juicio, Juramento sagrado y Último sacrificio. La única habilidad que consume vida propia para daño verdadero es Juicio del templario.

### Berserker — Rottweiler (berserker)

Diseño revisado y aprobado por Roberto. Armamento: dos hachas. Stats principales: Fuerza, Agilidad y Vitalidad. Esta ficha no activa mecánicas ni modifica modelos. Los números son iniciales de balance.

**Furia:** recurso adicional al maná, de 0 a 100. Ataque básico +5, básico crítico +8 (en lugar de +5), recibir golpe enemigo +5, eliminar enemigo +15, Rugido salvaje +25. Disminuye fuera de combate (ritmo pendiente). Bonos de daño físico y velocidad de ataque: 0–24 = 0%; 25–49 = 5%; 50–74 = 10%; 75–99 = 15%; 100 = 20%. El jugador puede elegir versión normal o gastar Furia para potenciar una habilidad; si no tiene suficiente, conserva la versión normal.

| Rama | Orden | Habilidad | Base | Furia y mejora | CD (s) |
|---|---:|---|---|---|---:|
| Hachas | 1 | Hachazo doble | 2 × 110% AD | 15: tercer golpe, 330% AD total | 4 |
| Hachas | 2 | Desgarro brutal | 220% AD + sangrado acumulable de 60% AD total en 5 s | 20: duplica sangrado | 8 |
| Hachas | 3 | Hacha arrojadiza | 200% AD, ralentiza 40% 3 s | 15: inmoviliza 1,5 s | 10 |
| Hachas | 4 | Ciclón sangriento | 75% AD/s en área 3 s; permite desplazarse | 25: dura 5 s | 18 |
| Hachas | 5 | Ejecución salvaje | 400% AD, doble contra enemigos con menos de 25% vida | 30: umbral 35% | 60 |
| Furia | 1 | Rugido salvaje | Genera 25 de Furia | No consume | 15 |
| Furia | 2 | Salto furioso | 200% AD y derribo en área | 20: área +50% | 12 |
| Furia | 3 | Rabia descontrolada | +35% daño físico y +15% daño recibido 8 s | 25: elimina penalización | 25 |
| Furia | 4 | Frenesí | +45% ASPD y +20% movimiento 8 s | 20: dura 12 s | 30 |
| Furia | 5 | Furia primigenia | 12 s; daño físico +0,6% y ASPD +0,4% por punto consumido. Habilidades potenciadas sin gasto durante el efecto | Mínimo 50; consume toda la Furia (50–100) | 90 |
| Supervivencia | 1 | Sed de sangre | 20% robo de vida 8 s | 20: 30% robo de vida | 20 |
| Supervivencia | 2 | Segundo aire | 25% VMáx + 1,5 × VIT | 25: 35% VMáx + 1,5 × VIT | 30 |
| Supervivencia | 3 | Revancha | Almacena 30% de daño recibido durante 5 s; siguiente ataque devuelve lo almacenado +100% AD; límite del daño almacenado 250% AD. No reduce daño recibido | 20: almacena 50% | 20 |
| Supervivencia | 4 | Rompecadenas | Elimina estados de control actuales (congelación, petrificación, inmovilización, aturdimiento) | 25: inmunidad a nuevos controles 3 s | 40 |
| Supervivencia | 5 | Último aliento | 6 s sin bajar de 1 vida; eliminar enemigo durante el efecto recupera 25% VMáx | 40: primera eliminación recupera 40% VMáx en vez de 25% | 120 |

**Pasivas de Hachas:** Hojas dentadas (+20% sangrado), Fuerza brutal (+15% daño físico), Verdugo (+20% daño contra enemigos con menos de 25% vida).

**Pasivas de Furia:** Sangre hirviente (+20% generación de Furia), Ira creciente (-15% consumo de Furia, excepto Furia primigenia), Instinto salvaje (+25% ASPD con menos de 30% vida).

**Pasivas de Supervivencia:** Duro de roer (+12% VMáx), Devorador (+5% robo de vida), Heridas de guerra (+25% curación recibida con menos de 25% vida).

La versión revisada sustituye Intimidación, Instinto de supervivencia y Lucha hasta la muerte. Revancha devuelve daño almacenado sin volver a escalar esa parte. Pendientes de balance técnico: frecuencia de generación al recibir golpes, límite del sangrado, redondeo del coste, acumulación de bonos y límites PvP. No se modifican todavía el catálogo activo, el cliente, el servidor ni los recursos 3D.

### Lancero arcano — Pastor alemán (guardian)

Diseño aprobado por Roberto: segundo tanque de los perros, híbrido AD/AP. Usa exclusivamente una lanza arcana a dos manos, sin escudo; conserva el ID interno guardian. Tres ramas: Lanza, Dominio elemental y Anclaje. No activa mecánicas ni modifica modelos; valores de balance iniciales.

**Sellos arcanos:** los ataques físicos y mágicos aplican sellos; máximo de cinco activos en total por Lancero, distribuibles entre varios enemigos o acumulables en un jefe. Cada sello sobre un objetivo aumenta en 4% el daño físico y mágico que el Lancero le inflige (máximo 20%). Cada sello activo reduce en 5% el daño recibido desde enemigos marcados, hasta 25%. Se pueden conservar para resistir o aumentar daño, consumir en ataques físicos o detonar mágicamente. La aplicación por impacto múltiple, duración y condiciones de expiración requieren balance; no se genera un sello por cada golpe de una misma habilidad indiscriminadamente. No se añade un elemento arcano a la tabla general.

**Afinidad seleccionable de la lanza:** un elemento a la vez, sin ocupar un slot de habilidad. Fuego quema (40% AP total/4 s); Agua/Hielo 40% probabilidad de congelar 2 s; Naturaleza (incluye Tierra y Viento) cura al propio Lancero un 3% de VMáx propia + 20% AP al acertar una habilidad elemental, CD interno 3 s; Electricidad aumenta su velocidad de movimiento 25% durante 4 s, no acumulable. Estos efectos exclusivos no reemplazan los estados y afinidades generales del juego (por ejemplo, petrificado y Electrificado siguen existiendo para otras fuentes). Las habilidades físicas neutras mantienen su AD; las elementales usan el elemento elegido y AP.

| Rama | Orden | Habilidad | Mecánica y escalado | CD (s) |
|---|---:|---|---|---:|
| Lanza | 1 | Estocada doble | 2 × 110% AD; un sello por lanzamiento exitoso | 4 |
| Lanza | 2 | Barrido imperial | 180% AD en área, empuja y aplica sellos | 8 |
| Lanza | 3 | Lanza giratoria | 300% AD total en área; recibe la bonificación de sellos | 12 |
| Lanza | 4 | Perforación rúnica | 260% AD +30% AD por sello que decida consumir | 15 |
| Lanza | 5 | Mil lanzas | 5 × 80% AD +200% AD de remate; puede consumir sellos para daño físico adicional (coeficiente pendiente) | 60 |
| Dominio elemental | 1 | Estocada elemental | 180% AP, proyectil del elemento seleccionado | 5 |
| Dominio elemental | 2 | Ruptura elemental | 220% AP en área, elemento seleccionado | 10 |
| Dominio elemental | 3 | Lanza del elemento | 250% AP del elemento seleccionado; aplica su efecto exclusivo según las reglas anteriores | 15 |
| Dominio elemental | 4 | Resonancia elemental | 100% AP +40% AP por sello consumido; detonación del elemento seleccionado | 20 |
| Dominio elemental | 5 | Lanzas del firmamento | Seis lanzas elementales del cielo, 100% AP por impacto en su área | 60 |
| Anclaje | 1 | Desafío rúnico | Provoca monstruos 5 s y genera dos sellos, respetando el límite global | 12 |
| Anclaje | 2 | Atracción gravitatoria | Atrae enemigos cercanos, 100% AP | 15 |
| Anclaje | 3 | Cuerpo rúnico | +30% defensa física y mágica durante 8 s | 25 |
| Anclaje | 4 | Raíces arcanas | Inmoviliza 2 s y genera sellos en enemigos afectados | 25 |
| Anclaje | 5 | Dominio gravitatorio | Genera sellos hasta el máximo y duplica durante 10 s la reducción otorgada por ellos, hasta 50% | 90 |

**Pasivas de Lanza:** Maestría de lanza (+15% daño físico), Alcance superior (+1 bloque), Punta penetrante (+15% penetración física).

**Pasivas propuestas de Dominio elemental:** Poder arcano (+15% AP), Dominio elemental (en lugar de Conductividad exclusivamente eléctrica; mejora de afinidades pendiente de balance), Resonancia profunda (+10% AP por sello detonado).

**Pasivas de Anclaje:** Constitución rúnica (+15% VMáx), Anclaje permanente (aumenta duración de sellos; valor pendiente), Armadura arcana (resistencia mágica adicional equivalente a 10% AP).

**Pendientes de balance:** duración y renovación de sellos; asignación al alcanzar el límite; coeficiente de consumo físico del remate; aplicación de estados por lanzamiento y límites de controles PvP; acumulación de resistencias. Diferenciar daño que escala con AD y AP del elemento utilizado. No aplicar dos veces el escalado o la bonificación de sellos.

### Ninja — Husky siberiano

Diseño aprobado: movilidad, armas arrojadizas y engaño. Daño físico AD. Shuriken exige armas arrojadizas, Ninjatō exige espada ninja, Engaño admite ambas. Un solo señuelo persistente, duración 6 s; se puede intercambiar con él o detonarlo.

| Rama | Activa | Efecto | CD (s) |
|---|---|---|---:|
| Shuriken | Shuriken triple | 3×70% AD | 5 |
| Shuriken | Abanico de acero | Cono 150% AD | 8 |
| Shuriken | Estrella de retorno | 140% AD por impacto de ida y vuelta | 12 |
| Shuriken | Dardo entorpecedor | 130% AD, ralentiza 40% 3 s | 15 |
| Shuriken | Tormenta de acero | 10×50% AD en área | 60 |
| Ninjatō | Corte rápido | 2×100% AD | 4 |
| Ninjatō | Corte relámpago | Desplazamiento hacia enemigo, 180% AD, reinicia CD al eliminar | 10 |
| Ninjatō | Contraataque | Postura defensiva; responde al siguiente ataque con 250% AD y aturdimiento | 15 |
| Ninjatō | Tajo del viento norte | Cono 230% AD | 18 |
| Ninjatō | Danza lunar | 6×70% AD, desplazándose entre enemigos | 60 |
| Engaño | Sustitución | Esquiva siguiente ataque físico, retrocede y deja señuelo | 20 |
| Engaño | Bomba de humo | Ciega en área 3 s | 18 |
| Engaño | Intercambio | Cambia posición con señuelo | 12 |
| Engaño | Señuelo explosivo | Consume señuelo, 180% AD en área, aturde 1 s | 15 |
| Engaño | Danza de los Espejismos | 8 s, tres desplazamientos en cualquier dirección, 150% AD por cada desplazamiento que atraviese al enemigo (450% AD máximo por objetivo). No atraviesa paredes ni funciona estando aturdido; solo siluetas visuales momentáneas, no clones invocados. | 75 |

Pasivas de Shuriken: Precisión ninja (+15% penetración física), Armas ligeras (+20% velocidad de ataque), Maestro arrojadizo (+20% alcance). De Ninjatō: Desenvaine veloz (+15% velocidad de ataque), Filo preciso (+15% crítico), Oportunista (+20% daño a enemigos bajo control). De Engaño: Pies ligeros (+15% velocidad de movimiento), Ilusión perfecta (+3 s de señuelo), Maestro del engaño (−15% CD de habilidades de rama). Valores iniciales, mecánicas sin duración explícita pendientes de balance.

### Chamán sanador — Golden Retriever

Diseño aprobado: bastón chamánico; Inteligencia/AP, sanación sostenida, apoyo territorial y control de naturaleza/agua. Vínculo ancestral: curar a aliados distintos concede hasta cinco cargas, +4% curación por carga; no repetir cargas por pulsos sobre el mismo aliado, expiran tras 15 s sin renovación. A cinco cargas puede potenciar ciertas habilidades (interacciones específicas pendientes por definir).

| Rama | Activa | Efecto | CD (s) |
|---|---|---|---:|
| Sanación ancestral | Toque sanador | 15% VMáx del objetivo +80% AP | 5 |
| Sanación ancestral | Semilla de vida | 3% VMáx del objetivo +15% AP por segundo, 5 s | 10 |
| Sanación ancestral | Curación en cadena | Rebota entre hasta cinco aliados, pierde 15% de potencia por salto; curación inicial pendiente de balance | 12 |
| Sanación ancestral | Purificación ancestral | Elimina estados negativos, cura 10% VMáx del objetivo +60% AP | 20 |
| Sanación ancestral | Gran espíritu | Resucita hasta tres aliados cercanos con 30% de vida y maná | 180 |
| Tótems | Tótem de vida | Curación periódica en área durante 10 s; coeficiente pendiente | 18 |
| Tótems | Tótem de guerra | +15% AD y AP a aliados cercanos | 25 |
| Tótems | Tótem protector | −20% daño recibido por aliados en área | 30 |
| Tótems | Tótem espiritual | +3% maná máximo por segundo durante 6 s | 35 |
| Tótems | Santuario ancestral | Un tótem superior que cura, protege y potencia el daño durante 10 s; valores pendientes | 90 |
| Naturaleza | Espinas del bosque | 150% AP, naturaleza | 4 |
| Naturaleza | Raíces atrapantes | 100% AP en área, inmoviliza 2 s | 12 |
| Naturaleza | Torrente espiritual | 220% AP de agua, empuja enemigos | 10 |
| Naturaleza | Ira de la naturaleza | 280% AP en área, derriba | 18 |
| Naturaleza | Bosque ancestral | 80% AP por segundo durante 6 s, ralentiza 35% | 60 |

Solo un tótem activo; colocar otro reemplaza el anterior. Destructible; resistencia escala con INT. Efectos idénticos no se acumulan entre chamanes. Duraciones no especificadas, radio, vida y coeficientes pendientes de balance.

Pasivas de Sanación ancestral: Sabiduría ancestral (+15% curación), Regeneración profunda (+20% duración de curaciones periódicas), Instinto sanador (+25% curación a objetivos por debajo de 30% de vida). De Tótems: Madera ancestral (+30% resistencia), Influencia espiritual (+25% radio), Maestro de tótems (+20% duración). De Naturaleza: Poder de la tierra (+15% daño naturaleza), Espíritu del río (+15% daño agua), Dominio natural (+20% duración de propias inmovilizaciones y ralentizaciones).

Estos diseños no sustituyen el catálogo activo ni modifican modelos, VFX o scripts.

### Brujo — Labrador

Diseño revisado: báculo oscuro, Inteligencia/AP, daño sostenido, maldiciones y absorción vital; no invocaciones. Mecánica Condenación: hasta tres maldiciones diferentes simultáneas por objetivo, cada una con efecto independiente; purificables; algunas habilidades aprovechan o consumen las maldiciones.

| Rama | Activa | Efecto | CD (s) |
|---|---|---|---:|
| Oscuridad | Orbe sombrío | 150% AP al explotar en área pequeña | 4 |
| Oscuridad | Rayo oscuro | 220% AP en línea, atraviesa enemigos | 8 |
| Oscuridad | Garras del abismo | 180% AP, petrifica 2 s | 15 |
| Oscuridad | Implosión | Consume maldiciones del objetivo: 160% AP +80% AP por maldición consumida | 16 |
| Oscuridad | Eclipse | Zona de oscuridad 6 s, 90% AP/s, reduce visión de enemigos dentro | 60 |
| Maldiciones | Maldición de agonía | 40% AP/s durante 6 s | 8 |
| Maldiciones | Maldición de debilidad | −20% AD/AP del enemigo durante 6 s | 12 |
| Maldiciones | Maldición de fragilidad | −25% defensa física y mágica del objetivo durante 6 s | 15 |
| Maldiciones | Contagio | Propaga maldiciones de un enemigo a cercanos, conserva duración restante | 20 |
| Maldiciones | Condena eterna | Aplica las tres maldiciones a enemigos en área durante 8 s | 75 |
| Magia de sangre | Drenaje vital | 60% AP/s durante 3 s; cura propia = 50% del daño infligido | 8 |
| Magia de sangre | Pacto de sangre | Sacrifica 10% VMáx propia, +30% AP durante 8 s | 25 |
| Magia de sangre | Explosión carmesí | Sacrifica 8% VMáx propia, causa 280% AP en área | 14 |
| Magia de sangre | Intercambio vital | Consume maldiciones de un enemigo: cura 5% VMáx propia +40% AP por cada maldición consumida | 20 |
| Magia de sangre | Señor de la sangre | 10 s, +35% vampirismo mágico, habilidades de sangre sin coste de vida | 90 |

Pasivas de Oscuridad: Poder oscuro (+15% AP), Oscuridad profunda (+15% crítico mágico), Condenación creciente (+5% daño mágico por maldición en objetivo). De Maldiciones: Agonía prolongada (+25% duración), Heridas malditas (−20% curación externa recibida por malditos), Plaga persistente (transfiere maldiciones al morir objetivo). De Magia de sangre: Vampirismo (cura 10% del daño mágico infligido), Poder prohibido (hasta +20% AP conforme pierde vida), Sangre oscura (+20% efectividad de absorciones propias).

Valores iniciales sujetos a balance; límites de propagación, acumulación de vampirismo, coste mínimo de vida y alcance pendientes de validación. Solo documentación, sin modificar catálogo activo.

### Rastreador — Beagle

Diseño aprobado: Destreza/AD. Escopeta (corta distancia), dos pistolas (cadencia y movilidad), rifle de francotirador (daño individual y alcance). Cada rama exige su arma. Conservar pasiva racial Nariz de oro (detecta enemigos ocultos cercanos).

Munición y recarga: escopeta 4 cargas/1,8 s; pistolas 16/1,2 s; francotirador 5/2 s. Recarga automática al agotar y manual; Destreza reduce recarga con límite pendiente. Cartuchos neutro, Fuego, Agua/Hielo, Naturaleza o Electricidad; conserva AD y aplica reglas generales. Costes por habilidad pendientes.

| Rama | Activa | Efecto | CD (s) |
|---|---|---|---:|
| Escopeta | Escopetazo | 180% AD en cono, +30% daño a corta distancia | 4 |
| Escopeta | Impacto de retroceso | 150% AD y empuja enemigos frontales | 10 |
| Escopeta | Doble cañón | 2×130% AD, derriba 1 s | 12 |
| Escopeta | Cartucho explosivo | 250% AD en área | 16 |
| Escopeta | Aliento de dragón | 400% AD Fuego en cono +30% AD/s quemadura 4 s | 60 |
| Pistolas | Disparo doble | 2×90% AD | 4 |
| Pistolas | Deslizamiento ofensivo | Deslizamiento direccional, 3×60% AD | 8 |
| Pistolas | Lluvia de plomo | 8×35% AD en cono | 12 |
| Pistolas | Recarga instantánea | Recarga completa, +30% ASPD 4 s | 20 |
| Pistolas | Danza de plomo | 6 s: +50% ASPD, +30% movimiento, básicos sin detenerse ni consumir munición | 65 |
| Francotirador | Disparo preciso | 200% AD | 6 |
| Francotirador | Marca del cazador | Revela 8 s, +15% daño propio al marcado | 12 |
| Francotirador | Disparo de supresión | 160% AD, inmoviliza 2 s | 14 |
| Francotirador | Bala perforante | 300% AD en línea, ignora 30% armadura | 18 |
| Francotirador | Último disparo | Preparación 1,5 s, 500% AD +15% vida faltante del objetivo | 75 |

Pasivas de Escopeta: Calibre pesado (+20% daño a corta distancia), Recarga táctica (−20% tiempo recarga), Fuerza de impacto (+25% penetración física con escopeta). De Pistolas: Gatillo fácil (+20% ASPD), Precisión dual (+20% crítico), Tirador móvil (reduce parcialmente penalización de movimiento al atacar fuera de definitiva; porcentaje pendiente). De Francotirador: Visión de águila (+25% alcance), Precisión absoluta (+25% daño crítico), Paciencia del cazador (+5% daño del siguiente disparo por segundo inmóvil, máximo 25%).

## Aprobación y fuente oficial

Roberto Riveros aprobó los 14 árboles originales el 1 de enero de 2027. Son las habilidades oficiales de diseño: 42 ramas, 210 activas (42 definitivas). Los parámetros pendientes y los valores iniciales no se consideran probados. Las pasivas de Artes marciales del Monje siguen pendientes de especificación.

El catálogo estructurado oficial es [HABILIDADES_OFICIALES.json](HABILIDADES_OFICIALES.json). Las claves de diseño identifican cada habilidad por profesión, rama y orden, no por raza; no sustituyen IDs persistentes. El catálogo jugable se migra de forma compatible con guardados, cliente y servidor, sin afirmar que una nueva mecánica funciona antes de implementarla.

### Unificación visual por profesión — Brujo

Selección aprobada por Roberto Riveros el 1 de enero de 2027 tras revisar las cuatro variantes de los 15 hechizos activos en Godot: Labrador (morado/verde), Labradora (magenta/menta), Husky (aurora) y Beagle (base). Se define una única referencia visual por hechizo, sin depender de la raza o el sexo, mediante `juego3d/habilidades/recetas_brujo.gd`.

| Hechizo del catálogo jugable | Original visual aprobado |
|---|---|
| Orbe sombrío | Labrador, morado/verde |
| Garras del abismo | Labrador, morado/verde |
| Rayo oscuro | Husky, aurora |
| Vacío | Labrador, morado/verde |
| Eclipse | Labrador, morado/verde |
| Maldición de pulgas | Labrador, morado/verde |
| Mirada de piedra | Husky, aurora |
| Mal de ojo | Labrador, morado/verde |
| Plaga | Husky, aurora |
| Maldición ancestral | Labrador, morado/verde |
| Hueso fantasma | Labrador, espectral |
| Sello de piedra | Labrador, ritual pétreo |
| Espíritu guardián | Labrador, espectral |
| Aullido fantasma | Labrador, espectral |
| Manada espectral | Labrador, espectral |

Las 12 recetas del Labrador usan la misma paleta original (no se selecciona una distinta por género); las tres del Husky comparten sus piezas originales. Se comparte también la carga visual; se conserva la animación corporal de cada raza. Los anclajes se adaptan a la punta del arma o a una posición de respaldo si no existe el hueso Frasco. Los impactos y estados globales del Brujo no tienen el adorno racial adicional del Husky. Las otras profesiones conservan sus efectos propios. Se conservan los recursos de las variantes anteriores; no se modifican modelos, sonido, daño, estados, enfriamientos ni IDs del catálogo jugable.

Orbe sombrío, Rayo oscuro, Garras del abismo y Eclipse conservan directamente estos efectos para el nuevo árbol oficial. Las restantes recetas son una biblioteca de referencia aprobada para adaptar futuros hechizos del Brujo (no sustituyen las nuevas mecánicas ni reintroducen invocaciones en el árbol oficial). La migración de las habilidades nuevas es una fase separada. La comprobación de las recetas de referencia se hizo en un escenario aislado de Godot: 15 hechizos, cuatro variantes de actores de prueba; el test de selección abarca las seis combinaciones de raza/sexo. Pendiente verificar en partida completa con modelos, casteo real, estados y red.

Las demás profesiones seguirán el mismo proceso: revisar sus variantes existentes, elegir el original visual con Roberto, usar una única receta por habilidad y adaptar exclusivamente anclajes y animaciones corporales.

## Primera entrega de efectos 3D

- `juego/datos/rediseno_vfx.json` contiene los 135 perfiles de prototipo, sus escalados y mecánicas previstas. Se genera con `python3 herramientas/rediseno_vfx.py`. No sustituye el catálogo activo.
- Visor: `godot --path . pruebas/rediseno_vfx.tscn`. Se puede elegir cualquiera de las nueve profesiones y repetir sus efectos. Usa muñecos de prueba, no los modelos finales.
- Prueba sin ventana: `godot --headless --path . pruebas/rediseno_vfx.tscn -- --test`. Comprueba 135 instancias y su limpieza, no calidad artística, animaciones ni resultados de combate.
- Primeras habilidades activas ajustadas: Tajo giratorio (220% AD), Corte del rey (dos ondas de fuego perforantes de 250% AD, con velocidad y tiempo de llegada), Tormenta de cerezos (8×65% AD + 180% AD de remate). Se mantienen IDs y árboles actuales. La doble animación de mandoble, restricciones de armas y las demás mecánicas requieren integración posterior.
- La matriz tiene efectos procedurales exploratorios; bestias, dragones, estasis, barreras, efectos persistentes, etc. requieren modelado y refinamiento específicos. No se han verificado aún con los esqueletos y mapas completos ni en una partida multijugador.


## Segunda entrega: Mago

Se migraron doce hechizos al catálogo jugable sin cambiar IDs ni posiciones del árbol: Bola de fuego, Muro de llamas (daño, quemadura y empuje), Lluvia de meteoros, Lanza de hielo, Nova congelante, Sello glacial, Ventisca, Descarga eléctrica, Relámpago celestial, Paso relámpago, Tormenta encadenada y Cólera de los cielos. Los efectos del esqueleto del Esfinge se prolongan hasta el último impacto; sello con destello breve, cristalización solo por el estado real, teletransporte con rayos dorados. Los valores son de rango 1 y siguen las mejoras actuales.

Segunda migración: Llamarada reveladora sustituye Dardo de fuego (mismo ID), con onda de fuego de radio 4, 120% AP y revelado de 5 s; Prisión de hielo sustituye Fragmentos de hielo (mismo ID), con 3 s de estasis personal, CD45 y cristales que se rompen al finalizar. Se protege el movimiento, ataque, lanzamiento, daño, curación y nuevos estados en cliente y servidor. Las pruebas del match comprueban duración, bloqueo y expiración. Los efectos visuales aún requieren revisión dentro del juego.

Tercera migración: Torrente infernal reemplaza Columna de fuego, manteniendo ID y nivel original. Mantener el botón abre un canal; hasta 12 pulsos de 60% AP en cono de 5 bloques y 65°, coste de 2% del maná máximo por pulso (24% máximo), movimiento al 50%, quemadura y CD15 al terminar. El servidor comprueba cadencia, alcance, dirección y un golpe por objetivo por pulso; el maná sigue administrado por el cliente como las demás habilidades. Muro de llamas: barrera de 5 bloques durante 5 s, con prueba del segmento de movimiento y bloqueo del otro bando en servidor y cliente; los aliados la atraviesan. Los monstruos de movimiento local también respetan la barrera al caminar. Falta comprobar efectos, colisiones especiales de monstruos/bots y sincronización en partida real.

Cuarta migración: orden definitivo de 15 activas en cinco filas por rama (una por fila). Los nueve talentos conservan sus identificadores internos; se actualizan sus nombres, efectos y posición. El árbol de la misión de prueba se regenera para que los 80 niveles tengan una asignación legal. Los personajes conservan los rangos que cumplen la nueva fila y requisitos; solo los incompatibles se devuelven como puntos libres, y se limpian exclusivamente sus slots afectados. No hay pérdida de puntos ni de nivel. El servidor y el cliente usan la misma migración selectiva, sin cambiar otras clases. Los valores de talentos no especificados en el diseño son una primera propuesta de balance.

Pendientes: aplicación elemental autoritativa en PvP, verificación visual del árbol y habilidades dentro de una partida completa.
