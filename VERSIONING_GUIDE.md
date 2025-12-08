# Guía de Versionado de Menús

## Sistema de Versionado x.z

La API implementa un sistema automático de versionado que detecta el tipo de cambio y actualiza la versión automáticamente.

### Nomenclatura

```
Versión: x.z

x = Versión Mayor (cambios estructurales)
z = Versión Menor (cambios en características)
```

---

## Reglas de Incremento

### Cambio Estructural: x se incrementa, z se reinicia a 0

**Se incrementa x cuando:**
- ✅ Se agrega un nuevo item al menú
- ✅ Se elimina un item del menú

**Ejemplo:**
```
Menú v1.5 con 5 items
↓ Se agrega un nuevo item
Menú v2.0 con 6 items
```

### Cambio en Características: z se incrementa

**Se incrementa z cuando:**
- ✅ Cambia el precio de un item
- ✅ Se modifican los ingredientes
- ✅ Se modifican los aliases
- ✅ Se modifican las opciones de modificación (removable, addable, substitutable)
- ✅ Se modifica cualquier propiedad de un item existente

**Ejemplo:**
```
Menú v1.0 con 5 items (Picada Chili: $38000)
↓ Se cambia precio de Picada Chili a $40000
Menú v1.1 con 5 items (Picada Chili: $40000)

↓ Se agregan más ingredientes a Picada Chili
Menú v1.2 con 5 items (Picada Chili con más ingredientes)

↓ Se agrega un nuevo item
Menú v2.0 con 6 items
```

---

## Almacenamiento de Datos

### Base de Datos: MongoDB

#### Colección `menus` (Tabla maestra)
Contiene el menú **actual** con la versión más reciente:

```json
{
  "_id": ObjectId("507f1f77bcf86cd799439011"),
  "client_id": "test_client",
  "franchise_id": "test_store",
  "locale": "es-CO",
  "version": "2.1",
  "items": [...],
  "created_at": "2025-12-08T10:30:00Z"
}
```

#### Colección `menus_versions` (Historial)
Almacena **todas las versiones** de cada menú:

```json
[
  {
    "menu_id": ObjectId("507f1f77bcf86cd799439011"),
    "version": "1.0",
    "client_id": "test_client",
    "franchise_id": "test_store",
    "locale": "es-CO",
    "items": [...],
    "created_at": "2025-12-08T10:30:00Z",
    "created_by": "system"
  },
  {
    "menu_id": ObjectId("507f1f77bcf86cd799439011"),
    "version": "1.1",
    "client_id": "test_client",
    "franchise_id": "test_store",
    "locale": "es-CO",
    "items": [...],
    "created_at": "2025-12-08T11:15:00Z",
    "created_by": "system"
  },
  {
    "menu_id": ObjectId("507f1f77bcf86cd799439011"),
    "version": "2.0",
    "client_id": "test_client",
    "franchise_id": "test_store",
    "locale": "es-CO",
    "items": [...],
    "created_at": "2025-12-08T14:45:00Z",
    "created_by": "system"
  },
  {
    "menu_id": ObjectId("507f1f77bcf86cd799439011"),
    "version": "2.1",
    "client_id": "test_client",
    "franchise_id": "test_store",
    "locale": "es-CO",
    "items": [...],
    "created_at": "2025-12-08T15:20:00Z",
    "created_by": "system"
  }
]
```

---

## Ejemplos Prácticos

### Ejemplo 1: Crear y Actualizar Precios

**1. Crear menú:**
```bash
POST /menus
{
  "client_id": "test_client",
  "franchise_id": "test_store",
  "locale": "es-CO",
  "items": [
    {"name": "Picada Chili", "price": 38000, ...},
    {"name": "Hamburguesa Suprema", "price": 25000, ...}
  ]
}
```
**Resultado:** Menú creado con v1.0

**2. Cambiar precio de Picada Chili:**
```bash
PUT /menus/507f1f77bcf86cd799439011
{
  "items": [
    {"name": "Picada Chili", "price": 40000, ...},  ← CAMBIO
    {"name": "Hamburguesa Suprema", "price": 25000, ...}
  ]
}
```
**Resultado:** Menú actualizado a v1.1 (z incrementado)

**3. Cambiar ingredientes de Hamburguesa:**
```bash
PUT /menus/507f1f77bcf86cd799439011
{
  "items": [
    {"name": "Picada Chili", "price": 40000, ...},
    {"name": "Hamburguesa Suprema", "price": 25000, 
     "ingredients": ["carne", "queso", "tomate", "lechuga", "cebolla"], ...}  ← CAMBIO
  ]
}
```
**Resultado:** Menú actualizado a v1.2 (z incrementado)

---

### Ejemplo 2: Agregar un Nuevo Item

**1. Menú actual: v1.2 con 2 items**

**2. Agregar un nuevo item:**
```bash
PUT /menus/507f1f77bcf86cd799439011
{
  "items": [
    {"name": "Picada Chili", "price": 40000, ...},
    {"name": "Hamburguesa Suprema", "price": 25000, ...},
    {"name": "Wrap de Pollo", "price": 23000, ...}  ← NUEVO ITEM
  ]
}
```
**Resultado:** Menú actualizado a v2.0 (x incrementado, z reiniciado a 0)

---

### Ejemplo 3: Eliminar un Item

**1. Menú actual: v2.0 con 3 items**

**2. Eliminar el Wrap de Pollo:**
```bash
PUT /menus/507f1f77bcf86cd799439011
{
  "items": [
    {"name": "Picada Chili", "price": 40000, ...},
    {"name": "Hamburguesa Suprema", "price": 25000, ...}
    ← Wrap eliminado
  ]
}
```
**Resultado:** Menú actualizado a v3.0 (x incrementado, z reiniciado a 0)

---

## Consultar el Historial

### Obtener todas las versiones de un menú:

```bash
GET /menus/507f1f77bcf86cd799439011/history
```

**Respuesta:**
```json
[
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "1.0",
    "items": [2 items],
    "created_at": "2025-12-08T10:30:00Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "1.1",
    "items": [2 items],
    "created_at": "2025-12-08T11:15:00Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "1.2",
    "items": [2 items],
    "created_at": "2025-12-08T12:00:00Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "2.0",
    "items": [3 items],
    "created_at": "2025-12-08T14:45:00Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "3.0",
    "items": [2 items],
    "created_at": "2025-12-08T16:30:00Z",
    "created_by": "system"
  }
]
```

### Obtener una versión específica:

```bash
GET /menus/507f1f77bcf86cd799439011/versions/1.2
```

**Respuesta:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "menu_id": "507f1f77bcf86cd799439011",
  "version": "1.2",
  "client_id": "test_client",
  "franchise_id": "test_store",
  "locale": "es-CO",
  "items": [
    {"name": "Picada Chili", "price": 40000, ...},
    {"name": "Hamburguesa Suprema", "price": 25000, ...}
  ],
  "created_at": "2025-12-08T12:00:00Z",
  "created_by": "system"
}
```

---

## Cómo Funciona Internamente

### Lógica de Comparación

La API detecta cambios comparando:

1. **Cantidad de items:**
   - Si cambia → Cambio estructural (x se incrementa)

2. **Nombres de items:**
   - Si hay items nuevos o faltantes → Cambio estructural (x se incrementa)

3. **Propiedades de items:**
   - Si alguna propiedad cambió (precio, ingredientes, etc.) → Cambio en características (z se incrementa)

### Ejemplo de Comparación:

```python
# Menú anterior (v1.0)
items_old = [
  {"name": "Picada Chili", "price": 38000, "ingredients": ["carne", "chorizo"]},
  {"name": "Hamburguesa", "price": 25000}
]

# Nuevo menú enviado
items_new = [
  {"name": "Picada Chili", "price": 40000, "ingredients": ["carne", "chorizo"]},  ← Precio cambió
  {"name": "Hamburguesa", "price": 25000}
]

# Comparación:
# - Mismo número de items (2 = 2) ✓
# - Mismos nombres (Picada Chili, Hamburguesa) ✓
# - Picada Chili tiene propiedades diferentes (38000 vs 40000) ✗
# → Resultado: "characteristics" → z se incrementa → v1.1
```

---

## Consideraciones Importantes

### ¿Qué NO provoca cambio de versión?

- ✗ Cambiar `client_id` (solo metadatos)
- ✗ Cambiar `locale` (solo metadatos)
- ✗ Reordenar items (el contenido es el mismo)
- ✗ Cambiar el orden de ingredientes dentro de un item

⚠️ **Nota:** La API compara la estructura y contenido, no el orden.

### Recuperar Versiones Antiguas

Si necesitas restaurar una versión anterior:

1. Obtener la versión histórica:
   ```bash
   GET /menus/507f1f77bcf86cd799439011/versions/1.2
   ```

2. Actualizar el menú actual con esos datos:
   ```bash
   PUT /menus/507f1f77bcf86cd799439011
   { ...datos de v1.2... }
   ```

3. Esto creará una nueva versión (v4.0, v5.0, etc.) con el contenido antiguo.

---

## Integración con Servicios Externos

Cuando publicas un menú a un servicio externo (Predicción o NLU), la API envía:

```json
{
  "menu": {
    "id": "507f1f77bcf86cd799439011",
    "version": "2.1",
    "client_id": "test_client",
    "items": [...]
  }
}
```

El servicio externo puede usar la `version` para:
- Detectar si es una actualización (versión diferente)
- Decidir si necesita re-entrenar modelos
- Mantener historial de qué versión se procesó
