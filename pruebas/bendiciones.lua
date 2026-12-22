-- Ejecutar desde la raíz: lua pruebas/bendiciones.lua
local B = dofile("servidor/modulos/bendiciones.lua")
local F = dofile("servidor/modulos/fauna_astra.lua")
local c = {
  minutos_diarios=90, minutos_maximos=180, reinicio_hora_utc=5, ventana_combate_segundos=3,
  modos={ninguna={exp=1,botin=1,cartas=1}, experiencia={exp=2,botin=1,cartas=1},
    farmeo={exp=1,botin=2,cartas=1}, equilibrado={exp=1.5,botin=1.5,cartas=1},
    cartas={exp=1,botin=1,cartas=1.25}},
  consumibles={bendicion_15=15,bendicion_30=30},
  mision_diaria={derrotas=30,objeto="bendicion_15"},
  logro_semanal={derrotas=200,objeto="bendicion_30"},
  eventos={{id="prueba",inicio=1800000000,fin=1800000100,objeto="bendicion_15"}}
}
local T=10
local A=B.crear(c,T)
local now=1800000000
local n=0
local function check(v,desc) n=n+1; assert(v,desc) end
local function pj() return {x=1,z=0,ko=0,progreso={bolsa={}},bendiciones=A.cargar(nil,now)} end
local a,b,z=pj(),pj(),pj()
check(a.bendiciones.segundos==5400,"90 minutos iniciales")
check(A.cargar(a.bendiciones,now+86400).segundos==10800,"acumula otro día")
check(A.cargar(a.bendiciones,now+86400*5).segundos==10800,"tope")
check(A.cambiar(a,"experiencia",0,now),"elige modo")
check(A.rates(a,0,now,true).exp==1,"sin aportación no bonifica")
A.actualizar(a,100,now,true)
check(a.bendiciones.segundos==5400,"idle no gasta")
A.tocar(a,100,now)
check(a.bendiciones.segundos==5399 and A.rates(a,100,now,true).exp==2,"cobra primer segundo y aplica x2")
check(A.rates(a,100,now,false).exp==1,"recompensa no elegible")
check(A.rates(b,100,now,true).exp==1 and b.bendiciones.segundos==5400,"independiente")
check(not A.cambiar(a,"farmeo",101,now),"no cambia en combate")
for tick=101,160 do A.actualizar(a,tick,now,true) end
check(a.bendiciones.segundos==5397 and not A.estado(a,160,now).activo,"se detiene tras ventana")
check(A.cambiar(a,"farmeo",160,now),"cambia fuera del combate")
A.tocar(a,160,now)
check(A.rates(a,160,now,true).botin==2 and A.rates(a,160,now,true).exp==1,"farmeo")
A.actualizar(a,161,now,false)
check(A.rates(a,161,now,true).botin==1,"sin tiempo al salir")
local guardado=A.cargar(a.bendiciones,now+60)
check(guardado.segundos==a.bendiciones.segundos,"persistencia y offline sin consumo")
check(A.cambiar(a,"equilibrado",170,now),"equilibrado")
A.tocar(a,170,now)
check(A.rates(a,170,now,true).exp==1.5 and A.rates(a,170,now,true).botin==1.5,"equilibrado x1.5")
A.actualizar(a,171,now,false)
check(A.cambiar(a,"cartas",180,now),"cartas")
a.bendiciones.segundos=1
A.tocar(a,180,now)
check(a.bendiciones.segundos==0 and A.rates(a,180,now,true).cartas==1.25,"ultimo segundo pagado")
A.actualizar(a,190,now,true)
local base=A.rates(a,190,now,true)
check(base.exp==1 and base.botin==1 and base.cartas==1,"SIN FATIGA: todo x1")
check(not A.cambiar(a,"experiencia",200,now),"sin saldo no habilita bonus")
a.progreso.bolsa.bendicion_15=1
check(A.usar(a,"bendicion_15",now) and a.bendiciones.segundos==900 and not a.progreso.bolsa.bendicion_15,"usa 15 min")
a.progreso.bolsa.bendicion_30=2
a.bendiciones.segundos=10000
check(not A.usar(a,"bendicion_30",now) and a.progreso.bolsa.bendicion_30==2,"no desperdicia objeto")
a.bendiciones.segundos=0
check(A.usar(a,"bendicion_30",now) and a.bendiciones.segundos==1800,"usa 30 min")
check(not A.usar(a,"oro",now),"objeto falso")
for i=1,30 do A.derrota(a,now) end
local r=A.premios(a,now)
check(#r==2 and r[1].clave=="diario" and r[2].clave=="evento","diaria y evento")
for _,p in ipairs(r) do A.cobrado(a,p,now) end
check(#A.premios(a,now)==0,"no duplica premios")
for i=31,201 do A.derrota(a,now) end
r=A.premios(a,now)
check(#r==1 and r[1].clave=="semanal","semanal")
A.cobrado(a,r[1],now)
local nueva=A.cargar(a.bendiciones,now+86400)
check(nueva.diarias==0 and not nueva.diario_cobrado and nueva.eventos.prueba,"renovacion diaria")
check(A.cargar(a.bendiciones,now+86400*7).semanales==0,"renovacion semanal")
check(B.cantidad("mat_1_a",3,2,function() error("azar innecesario") end)==6,"materiales")
check(B.cantidad("mat_1_b",1,1.5,function() return 0.1 end)==2,"redondeo hacia arriba")
check(B.cantidad("pocion_2",1,1.5,function() return 0.9 end)==1,"redondeo hacia abajo")
for _,id in ipairs({"oro","carta_raton","espada_rara","bendicion_15"}) do
  check(B.cantidad(id,1,2,function() error("azar raro") end)==1,"no duplica "..id)
end
-- Validación del punto de entrada de fauna real: daño, tanque y curador.
local fauna=F.crear({monstruos={{tipo="raton",x=0,z=0},{tipo="jefe",x=0,z=0}}},{monstruos={}},
  {monstruos={{id="raton",vida=100,ataque=10,velocidad=3,reaparece=2},
    {id="jefe",rango="jefe",vida=100,ataque=10,velocidad=3,reaparece=2}}},T)
a,b,z=pj(),pj(),pj(); a.party="uno"; b.party="uno"; z.party="otro"
A.cambiar(a,"experiencia",0,now); A.cambiar(b,"farmeo",0,now); A.cambiar(z,"cartas",0,now)
local s={tick=2,jugadores={a=a,b=b,z=z}}
local function premio() end
local function registro(j) A.tocar(j,s.tick,now) end
for id,j in pairs(s.jugadores) do
  fauna.recibir(s,id,j,70,{v=1,n=2,zona={{i=0,tipo="raton",gen=2,x=0,z=0},{i=1,tipo="jefe",gen=2,x=0,z=0}}},0,premio,registro)
end
fauna.recibir(s,"a",a,71,{i=0,gen=999,dano=10},80,premio,registro)
check(a.bendiciones.segundos==5400,"golpe invalido no consume")
fauna.recibir(s,"a",a,71,{i=1,gen=2,dano=10},80,premio,registro)
check(a.bendiciones.segundos==5400,"jefe no consume")
fauna.recibir(s,"a",a,71,{i=0,gen=2,dano=10},80,premio,registro)
check(a.bendiciones.segundos==5399,"golpe valido consume")
fauna.curacion(s,"b",b,5,registro)
check(b.bendiciones.segundos==5399 and s.fauna[0].part.b.c==5,"curador del grupo participa")
fauna.curacion(s,"z",z,5,registro)
check(z.bendiciones.segundos==5400,"curar ajeno no activa")
fauna.recibir(s,"a",a,77,{i=0,gen=2,d=5},80,premio,registro)
check(s.fauna[0].part.a.r==5,"tanque cuenta")
print("BENDICIONES OK: "..n.." comprobaciones")
