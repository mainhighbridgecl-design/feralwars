-- lua pruebas/cadaveres.lua
local C=dofile("servidor/modulos/cadaveres.lua").crear(10)
local a={presencia={user_id="a"},nombre="A",x=0,z=0,ko=0,mascota_recolecta=false}
local b={presencia={user_id="b"},nombre="B",x=0,z=0,ko=0,mascota_recolecta=true}
local st={tick=100}
local f={i=4,gen=12,tipo="rata",x=1,z=0}
local total=0
local function entregar(j,cosas)
  for _,c in ipairs(cosas) do total=total+c.n end
  return {}
end
C.depositar(st,a,f,{})
assert(#C.vista(st,a)==0)
C.depositar(st,a,f,{{id="mat",n=2},{id="carta",n=1}})
local v=C.vista(st,a)[1]
assert(v.propio and #v.cosas==2 and v.segundos==30)
assert(not C.vista(st,b)[1].propio and #C.vista(st,b)[1].cosas==0)
assert(not C.recoger(st,b,v.id,false,entregar) and total==0)
a.nombre="Otro"
assert(not C.recoger(st,a,v.id,false,entregar))
a.nombre="A"
a.x=9
assert(not C.recoger(st,a,v.id,false,entregar))
a.x=0;a.ko=1
assert(not C.recoger(st,a,v.id,false,entregar))
a.ko=0
assert(C.objetivo(st,a)==nil)
a.mascota_recolecta=true
assert(C.objetivo(st,a)==nil and not C.recoger(st,a,v.id,true,entregar))
st.tick=120
assert(C.objetivo(st,a)==v.id and C.objetivo(st,b)==nil)
C.depositar(st,b,f,{{id="otro",n=4}})
assert(C.vista(st,b)[1].propio and C.vista(st,a)[1].cosas[1].n==2)
-- espacio parcial: no se duplican artículos ya recibidos
local function parcial(j,cosas)
 total=total+1
 return {{id="mat",n=1},{id="carta",n=1}}
end
assert(C.recoger(st,a,v.id,true,parcial))
assert(C.vista(st,a)[1].cosas[1].n==1)
assert(C.recoger(st,a,v.id,true,entregar) and total==3)
assert(not C.recoger(st,a,v.id,false,entregar))
assert(C.vista(st,b)[1].propio)
assert(C.recoger(st,b,v.id,false,entregar) and total==7)
assert(#C.vista(st,a)==0 and #C.vista(st,b)==0)
C.depositar(st,a,{i=4,gen=13,tipo="rata",x=1,z=0},{{id="carta",n=1}})
assert(C.vista(st,a)[1].id~=v.id)
st.tick=420
C.limpiar(st)
assert(#C.vista(st,a)==0 and not C.recoger(st,a,"4:13",false,entregar))
print("CADAVERES OK: propiedad, grupo, distancia, KO, mascota, entrega parcial, expiración y generaciones")
