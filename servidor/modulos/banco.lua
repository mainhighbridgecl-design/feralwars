-- El registro del gremio es una copia recién leída. Nunca se muta la bolsa en vivo
-- antes de que Nakama confirme la escritura conjunta de personaje y gremio.
local B={}
local function copiar(t)
  local nuevo={}
  for k,v in pairs(t or {}) do nuevo[k]=v end
  return nuevo
end
function B.ocupado(g)
  local b=g and g.banco
  return b and (b.oro>0 or next(b.materiales)~=nil)
end

function B.vista(g,j,tipos,pila)
  local b=g.banco or {oro=0,revision=0,materiales={},historial={}}
  local bolsa={}
  for k,n in pairs(j.progreso.bolsa or {}) do
    if tipos[k]=="material" then bolsa[k]=n end
  end
  return {nombre=g.nombre,revision=b.revision,oro=b.oro,materiales=b.materiales,
          historial=b.historial,personal=j.oro or 0,bolsa=bolsa,pila=pila}
end

function B.mover(g,id,j,d,tipos,pila,ahora,guardar)
  if not g or not g.miembros[id] or j.gremio~=g.nombre or d.gremio~=g.nombre then
    return "El gremio cambió. Vuelve a abrir el banco."
  end
  local b=copiar(g.banco)
  b.revision,b.oro=b.revision or 0,b.oro or 0
  b.materiales,b.historial=copiar(b.materiales),copiar(b.historial)
  if d.revision~=b.revision then return "El saldo cambió. Revisa y confirma de nuevo." end
  local k,n=d.recurso,d.cantidad
  local oro=k=="oro"
  if type(k)~="string" or (not oro and tipos[k]~="material") then return "Recurso no admitido." end
  if type(n)~="number" or n<1 or n>999999999 or n~=math.floor(n) then return "Cantidad inválida." end
  local retiro=d.que=="banco_retirar"
  if not retiro and d.que~="banco_depositar" then return "Operación inválida." end
  if retiro and g.lider~=id and (oro or not (g.oficiales or {})[id]) then
    return "Tu rango no permite este retiro."
  end
  local bolsa=copiar(j.progreso.bolsa)
  local personal=oro and (j.oro or 0) or (bolsa[k] or 0)
  local fondo=oro and b.oro or (b.materiales[k] or 0)
  local delta=retiro and -n or n
  if personal-delta<0 or fondo+delta<0 then return "Saldo insuficiente." end
  if fondo+delta>(oro and 999999999 or 9999) then return "No hay espacio en el banco." end
  if retiro and not oro and personal+n>pila then return "No hay espacio en tu bolsa." end
  local nuevo=copiar(j)
  if oro then
    nuevo.oro=personal-delta
    b.oro=fondo+delta
  else
    nuevo.progreso=copiar(j.progreso)
    nuevo.progreso.bolsa=bolsa
    bolsa[k]=personal-delta>0 and personal-delta or nil
    b.materiales[k]=fondo+delta>0 and fondo+delta or nil
  end
  b.revision=b.revision+1
  table.insert(b.historial,1,{nombre=j.nombre,recurso=k,delta=delta,fecha=ahora,saldo=fondo+delta})
  if #b.historial>50 then table.remove(b.historial) end
  local anterior=g.banco
  g.banco=b
  if not pcall(guardar,g,nuevo) then
    g.banco=anterior
    return "No se pudo guardar. Actualiza el saldo."
  end
  j.oro,j.progreso=nuevo.oro,nuevo.progreso
  return nil
end
return B
