# 🚀 Implementación de Versionado x.z - Resumen Técnico

## ✅ Cambios Realizados

### 1. Base de Datos (MongoDB)

#### Nueva Colección: `menus_versions`
```
Almacena el historial completo de todas las versiones de cada menú
- menu_id: Referencia al menú
- version: Número de versión (ej: "1.0", "2.3")
- Todos los datos del menú en esa versión
- created_at: Timestamp
- created_by: Usuario que hizo el cambio
```

#### Colección Existente: `menus`
```
Ahora contiene solo la versión ACTUAL del menú
- Incluye el campo "version" con el número actual
- Los cambios aquí disparan la lógica de versionado
```

---

### 2. Lógica de Backend (Python/Flask)

#### Nuevas Funciones en `menu_service.py`

**`_increment_version(major_change=False)`**
- Incrementa automáticamente la versión
- Si `major_change=True`: x += 1, z = 0 (ej: 1.5 → 2.0)
- Si `major_change=False`: z += 1 (ej: 1.5 → 1.6)

**`_compare_items(old_items, new_items)`**
- Compara dos listas de items
- Detecta cambios estructurales (agregar/eliminar items)
- Detecta cambios en características (precios, ingredientes, etc.)
- Retorna: "structural", "characteristics", o "none"

**`_save_menu_version(menu_id, menu_data, version)`**
- Guarda una versión en `menus_versions`
- Incluye timestamp y metadatos

**`get_menu_history(menu_id)`**
- Retorna todas las versiones de un menú
- Ordenadas cronológicamente

**`get_menu_version(menu_id, version)`**
- Retorna una versión específica
- Útil para auditoría o recuperación de versiones antiguas

#### Cambios en Funciones Existentes

**`create_menu(menu)`**
- Ahora asigna versión "1.0" automáticamente
- Guarda la versión inicial en `menus_versions`

**`update_menu(menu_id, new_data)`**
- Ahora detecta el tipo de cambio
- Calcula la nueva versión automáticamente
- Guarda la nueva versión en el historial
- El usuario no necesita enviar la versión en el request

---

### 3. Nuevos Endpoints

**`GET /menus/<menu_id>/history`**
- Retorna el historial completo de versiones
- Status: 200 OK o 404 Not Found

**`GET /menus/<menu_id>/versions/<version>`**
- Retorna una versión específica
- Status: 200 OK o 404 Not Found

---

### 4. Flujo de Actualización

```
Usuario envía:
PUT /menus/507f... 
{ "items": [...nuevos items...] }

↓

Backend:
1. Obtiene el menú actual de BD
2. Compara items nuevos vs antiguos
3. Determina si es cambio estructural o de características
4. Calcula nueva versión automáticamente
5. Guarda en menus_collection (tabla maestra)
6. Guarda en menus_versions_collection (historial)

↓

Usuario recibe:
{ "updated": true }

El versionado fue automático sin que el usuario lo controlara
```

---

## 📊 Ejemplo de Flujo Completo

### Paso 1: Crear Menú
```bash
POST /menus
{
  "client_id": "restaurant_x",
  "franchise_id": "branch_1",
  "locale": "es-CO",
  "items": [
    {"name": "Picada", "price": 38000, "ingredients": [...]},
    {"name": "Hamburguesa", "price": 25000, "ingredients": [...]}
  ]
}
```
**Resultado BD:**
- `menus`: v1.0 (2 items)
- `menus_versions`: v1.0 guardada con timestamp

---

### Paso 2: Cambiar Precio
```bash
PUT /menus/507f...
{
  "items": [
    {"name": "Picada", "price": 40000, "ingredients": [...]},  ← CAMBIO
    {"name": "Hamburguesa", "price": 25000, "ingredients": [...]}
  ]
}
```
**Lógica Backend:**
1. Obtiene menú actual (v1.0, 2 items)
2. Compara: mismos 2 items, pero Picada cambió precio
3. Detecta: "characteristics"
4. Calcula: v1.0 + 1 en z = v1.1
5. Guarda en BD

**Resultado BD:**
- `menus`: v1.1 (2 items, precio actualizado)
- `menus_versions`: v1.0 y v1.1 guardadas

---

### Paso 3: Agregar Nuevo Item
```bash
PUT /menus/507f...
{
  "items": [
    {"name": "Picada", "price": 40000, "ingredients": [...]},
    {"name": "Hamburguesa", "price": 25000, "ingredients": [...]},
    {"name": "Wrap", "price": 23000, "ingredients": [...]}  ← NUEVO
  ]
}
```
**Lógica Backend:**
1. Obtiene menú actual (v1.1, 2 items)
2. Compara: ahora hay 3 items (antes 2)
3. Detecta: "structural"
4. Calcula: v1.1 → x + 1, z = 0 → v2.0
5. Guarda en BD

**Resultado BD:**
- `menus`: v2.0 (3 items)
- `menus_versions`: v1.0, v1.1, v2.0 guardadas

---

### Paso 4: Consultar Historial
```bash
GET /menus/507f.../history
```
**Respuesta:**
```json
[
  {"version": "1.0", "items": [2 items], "created_at": "2025-12-08T10:00:00Z"},
  {"version": "1.1", "items": [2 items], "created_at": "2025-12-08T11:00:00Z"},
  {"version": "2.0", "items": [3 items], "created_at": "2025-12-08T12:00:00Z"}
]
```

---

### Paso 5: Recuperar Versión Anterior
```bash
GET /menus/507f.../versions/1.0
```
**Respuesta:**
```json
{
  "version": "1.0",
  "items": [
    {"name": "Picada", "price": 38000, ...},
    {"name": "Hamburguesa", "price": 25000, ...}
  ]
}
```

---

## 🔍 Lógica de Comparación Detallada

### Escenario 1: Cambio Estructural ✓
```
items_old = [item1, item2]
items_new = [item1, item2, item3]  ← 3 items en lugar de 2

Resultado: "structural" → x se incrementa → z se reinicia a 0
```

### Escenario 2: Cambio de Características ✓
```
items_old = [
  {name: "Picada", price: 38000},
  {name: "Hamburguesa", price: 25000}
]

items_new = [
  {name: "Picada", price: 40000},  ← Precio cambió
  {name: "Hamburguesa", price: 25000}
]

Resultado: "characteristics" → z se incrementa
```

### Escenario 3: Sin Cambios
```
items_old = [item1, item2]
items_new = [item1, item2]

Resultado: "none" → No hay actualización de versión
```

### Escenario 4: Item Eliminado ✓
```
items_old = [item1, item2, item3]
items_new = [item1, item2]  ← item3 eliminado

Resultado: "structural" → x se incrementa → z se reinicia a 0
```

---

## 💾 Estructura de Datos MongoDB

### menus (Tabla Maestra)
```json
{
  "_id": ObjectId,
  "client_id": "string",
  "franchise_id": "string",
  "locale": "string",
  "version": "2.1",  ← Nueva versión
  "items": [...],
  "created_at": timestamp  ← opcional
}
```

### menus_versions (Historial)
```json
{
  "_id": ObjectId,
  "menu_id": ObjectId,  ← Referencia al menú
  "version": "1.0",
  "client_id": "string",
  "franchise_id": "string",
  "locale": "string",
  "items": [...],
  "created_at": timestamp,
  "created_by": "system"
}
```

---

## 🎯 Ventajas de Esta Implementación

✅ **Automático:** El usuario no necesita controlar las versiones  
✅ **Inteligente:** Detecta qué tipo de cambio es  
✅ **Auditable:** Historial completo guardado  
✅ **Recuperable:** Puedes restaurar versiones antiguas  
✅ **Semántico:** x.z es fácil de entender  
✅ **Escalable:** La lógica está separada en funciones  
✅ **Extensible:** Fácil agregar y.w en el futuro  

---

## 🔧 Mantenimiento Futuro

Si necesitas cambiar la lógica de versionado, solo modifica:

1. `_increment_version()` - Cambiar cómo se incrementan números
2. `_compare_items()` - Cambiar qué se considera "cambio estructural"
3. `_save_menu_version()` - Cambiar qué metadata se guarda

El resto del código seguirá funcionando automáticamente.

---

## 📝 Notas Importantes

- ⚠️ El campo `version` NO debe ser enviado por el cliente en PUT requests
- ⚠️ Se calcula y asigna automáticamente en el backend
- ⚠️ Si el cliente lo envía, será ignorado y calculado nuevamente
- ⚠️ La BD necesita estar limpia o migrarse si había menús antiguos sin versión

---

## 🚀 Próximos Pasos Opcionales

Si en el futuro necesitas:

1. **Usuario que hizo el cambio:** Agregar `user_id` en `_save_menu_version()`
2. **Descripción del cambio:** Agregar `change_description` en el historial
3. **Versionado más granular:** Pasar de x.z a x.y.z
4. **Tags o categorías:** Etiquetar versiones especiales
5. **Rollback automático:** Endpoint para restaurar versión anterior
