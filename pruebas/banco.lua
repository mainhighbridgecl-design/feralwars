local B=require("servidor.modulos.banco")
local g={nombre="Aurora",lider="a",miembros={a="Ana",b="Bea",c="Cami"},oficiales={b=true}}
local tipos={cobre="material",carta="carta"}
local function jugador(n)
  return {nombre=n,gremio="Aurora",oro=100,progreso={bolsa={cobre=50}}}
end
local a,b,c=jugador("Ana"),jugador("Bea"),jugador("Cami")
local function mover(id,j,k,n,rev,fallar)
  local d={que=n>0 and "banco_depositar" or "banco_retirar",cantidad=math.abs(n),gremio=g.nombre,
    recurso=k,revision=rev or (g.banco and g.banco.revision or 0)}
  local llamadas=0
  local err=B.mover(g,id,j,d,tipos,999,1234,function(reg,nuevo)
    llamadas=llamadas+1
    if fallar then error("fallo simulado") end
    assert(nuevo~=j and reg==g)
  end)
  assert(llamadas==((not err or fallar) and 1 or 0))
  return err
end
assert(not B.ocupado(g))
assert(mover("x",a,"oro",1))
assert(mover("a",a,"oro",101))
assert(mover("a",a,"carta",1))
assert(mover("a",a,"cobre",0))
assert(mover("a",a,"oro",0.5))
assert(mover("a",a,"oro",30,0,true))
assert(not g.banco and a.oro==100)
assert(not mover("c",c,"oro",70))
assert(mover("c",c,"oro",20,0))
assert(mover("b",b,"oro",-1))
assert(mover("a",a,"oro",-71))
assert(not mover("a",a,"oro",-70))
assert(c.oro==30 and a.oro==170 and not B.ocupado(g))
assert(not mover("c",c,"cobre",50))
assert(B.ocupado(g) and not c.progreso.bolsa.cobre)
assert(mover("c",c,"cobre",-1))
b.progreso.bolsa.cobre=999
assert(mover("b",b,"cobre",-1))
b.progreso.bolsa.cobre=50
assert(mover("b",b,"cobre",-10,3,true))
assert(g.banco.revision==3 and #g.banco.historial==3 and g.banco.materiales.cobre==50 and b.progreso.bolsa.cobre==50)
assert(not mover("b",b,"cobre",-50))
assert(b.progreso.bolsa.cobre==100 and not B.ocupado(g))
for i=1,30 do
  assert(not mover("a",a,"oro",15))
  assert(not mover("a",a,"oro",-15))
end
local v=B.vista(g,a,tipos,999)
assert(#v.historial==50 and v.historial[1].delta==-15 and v.historial[1].saldo==0 and v.personal==170)
print("BANCO OK · reversión, saldos, permisos, capacidad, revisión e historial de 50 movimientos")
