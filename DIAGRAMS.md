# 📊 Diagramas y Visualización - Sistema de Versionado x.z

## Diagrama de Flujo - Actualización de Menú

```
┌─────────────────────────────────┐
│   Cliente envía PUT /menus/{id} │
│   con nuevos datos de items     │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Backend obtiene menú actual    │
│  de colección 'menus'           │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Compara items:                 │
│  • Cantidad de items            │
│  • Nombres de items             │
│  • Propiedades de items         │
└──────────────┬──────────────────┘
               │
               ▼
        ┌──────┴──────┐
        │             │
        ▼             ▼
   ¿Cambio      ¿Cambio en
   Estructural? características?
        │             │
       SÍ            SÍ
        │             │
        ▼             ▼
   x += 1      z += 1
   z = 0       (x igual)
        │             │
        └──────┬──────┘
               │
               ▼
┌─────────────────────────────────┐
│  Calcula nueva versión:         │
│  • v1.2 → v2.0 (estructural)    │
│  • v1.2 → v1.3 (características)│
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Guarda en 'menus':             │
│  • Versión actualizada          │
│  • Nuevos datos                 │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Guarda en 'menus_versions':    │
│  • Nueva entrada histórica      │
│  • Timestamp                    │
│  • Todos los datos              │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Retorna: { "updated": true }   │
└─────────────────────────────────┘
```

---

## Diagrama de Versiones - Ejemplo Real

```
Timeline de un Menú:

┌─────────────────────────────────────────────────────────────────┐
│                    HISTORIAL DE VERSIONES                        │
└─────────────────────────────────────────────────────────────────┘

v1.0 ──────────────────────────────────── 2025-12-08 10:00:00
├─ 2 items: Picada Chili ($38,000), Hamburguesa ($25,000)
└─ Eventos: Creación inicial

    │ (Cambio: precio Picada 38K → 40K)
    ▼

v1.1 ──────────────────────────────────── 2025-12-08 10:15:00
├─ 2 items: Picada Chili ($40,000), Hamburguesa ($25,000)
└─ Eventos: Cambio de precio

    │ (Cambio: Picada con más ingredientes)
    ▼

v1.2 ──────────────────────────────────── 2025-12-08 10:30:00
├─ 2 items: Picada Chili (más ingredientes), Hamburguesa ($25,000)
└─ Eventos: Actualización de características

    │ (Cambio ESTRUCTURAL: +Wrap de Pollo)
    ▼

v2.0 ──────────────────────────────────── 2025-12-08 11:00:00
├─ 3 items: Picada, Hamburguesa, Wrap de Pollo
└─ Eventos: Adición de item (x+1, z=0)

    │ (Cambio: precio Hamburguesa 25K → 27K)
    ▼

v2.1 ──────────────────────────────────── 2025-12-08 11:30:00
├─ 3 items: Picada, Hamburguesa ($27,000), Wrap
└─ Eventos: Cambio de precio

    │ (Cambio ESTRUCTURAL: -Wrap de Pollo)
    ▼

v3.0 ──────────────────────────────────── 2025-12-08 12:00:00
├─ 2 items: Picada, Hamburguesa
└─ Eventos: Eliminación de item (x+1, z=0)
```

---

## Estructura de Base de Datos

```
MongoDB: menus_db
│
├─ menus (Colección - Tabla Maestra)
│  │
│  └─ Documento:
│     {
│       "_id": ObjectId("507f..."),
│       "version": "3.0",           ← Versión actual
│       "client_id": "restaurant_x",
│       "franchise_id": "branch_1",
│       "locale": "es-CO",
│       "items": [
│         {"name": "Picada", "price": 40000, ...},
│         {"name": "Hamburguesa", "price": 27000, ...}
│       ]
│     }
│
├─ menus_versions (Colección - Historial)
│  │
│  ├─ Documento v1.0:
│  │  {
│  │    "_id": ObjectId,
│  │    "menu_id": ObjectId("507f..."),
│  │    "version": "1.0",
│  │    "client_id": "restaurant_x",
│  │    "items": [
│  │      {"name": "Picada", "price": 38000, ...},
│  │      {"name": "Hamburguesa", "price": 25000, ...}
│  │    ],
│  │    "created_at": 2025-12-08T10:00:00Z,
│  │    "created_by": "system"
│  │  }
│  │
│  ├─ Documento v1.1:
│  │  {...}
│  │
│  ├─ Documento v1.2:
│  │  {...}
│  │
│  ├─ Documento v2.0:
│  │  {...}
│  │
│  ├─ Documento v2.1:
│  │  {...}
│  │
│  └─ Documento v3.0:
│     {
│       "_id": ObjectId,
│       "menu_id": ObjectId("507f..."),
│       "version": "3.0",
│       "items": [2 items],
│       "created_at": 2025-12-08T12:00:00Z,
│       "created_by": "system"
│     }
```

---

## Árbol de Endpoints

```
/menus
├── POST              Create (v1.0)
├── GET               List all
│
├── /{menu_id}
│  ├── GET            Get current version
│  ├── PUT            Update (recalculate version)
│  ├── DELETE         Delete menu
│  │
│  ├── /history
│  │  └── GET         Get all versions (timeline)
│  │
│  ├── /versions/{v}
│  │  └── GET         Get specific version
│  │
│  └── /publish
│     └── POST        Publish (with version info)
```

---

## Regla de Incremento - Visualización

```
                    VERSIÓN ACTUAL
                         │
                         ▼
        ┌────────────────────────────────────┐
        │   ¿Qué cambió en los items?        │
        └────────────┬─────────────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
         ▼                       ▼
   ┌─────────────┐         ┌─────────────┐
   │ Estructural │         │Características
   │ (items)     │         │  (precios,  │
   │             │         │ ingredientes)
   └────┬────────┘         └─────┬───────┘
        │                        │
        ▼                        ▼
   ┌──────────────┐        ┌──────────────┐
   │ x += 1       │        │ z += 1       │
   │ z = 0        │        │ x igual      │
   └──────────────┘        └──────────────┘
        │                        │
        ▼                        ▼
   v1.5 → v2.0              v1.5 → v1.6
   v2.3 → v3.0              v2.0 → v2.1
   v3.7 → v4.0              v3.5 → v3.6
```

---

## Comparación de Items - Lógica de Decisión

```
┌─ Compara OLD vs NEW ─────────────────────────────────────┐
│                                                            │
│  Paso 1: ¿Misma cantidad de items?                       │
│  ┌─── NO ────────────────────→ CAMBIO ESTRUCTURAL       │
│  │                                                        │
│  └─── SÍ                                                 │
│       │                                                  │
│       ▼                                                  │
│  Paso 2: ¿Mismos nombres de items?                      │
│  ┌─── NO ────────────────────→ CAMBIO ESTRUCTURAL       │
│  │                                                        │
│  └─── SÍ                                                 │
│       │                                                  │
│       ▼                                                  │
│  Paso 3: ¿Items tienen propiedades diferentes?          │
│  ┌─── SÍ ────────────────────→ CAMBIO CARACTERISTICAS  │
│  │                                                        │
│  └─── NO ─────────────────────→ SIN CAMBIOS            │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## Ejemplo Práctico - Transformación de Datos

```
REQUEST: PUT /menus/507f1f77bcf86cd799439011

{
  "items": [
    {"name": "Picada", "price": 40000},
    {"name": "Hamburguesa", "price": 27000},
    {"name": "Wrap"}  ← NUEVO
  ]
}

        ↓↓↓ BACKEND PROCESA ↓↓↓

OLD ITEMS (en BD):
[
  {"name": "Picada", "price": 40000},
  {"name": "Hamburguesa", "price": 27000}
]

NEW ITEMS (del request):
[
  {"name": "Picada", "price": 40000},
  {"name": "Hamburguesa", "price": 27000},
  {"name": "Wrap"}
]

COMPARACIÓN:
  • Cantidad: 2 ≠ 3 → CAMBIO ESTRUCTURAL
  • Tipo: "structural"

VERSION ANTERIOR: v2.1
NUEVA VERSION: v2.0 + 1 en x, z = 0 = v3.0

        ↓↓↓ RESPUESTA AL CLIENTE ↓↓↓

{ "updated": true }

        ↓↓↓ EN BASE DE DATOS ↓↓↓

menus:
{
  "version": "3.0",        ← ACTUALIZADO
  "items": [3 items]       ← ACTUALIZADO
}

menus_versions:
Documento nuevo agregado:
{
  "version": "3.0",
  "items": [3 items],
  "created_at": "ahora",
  "created_by": "system"
}
```

---

## Matriz de Cambios

```
┌─────────────────────────────────────────────────────────────┐
│  MATRIZ DE CAMBIOS: ¿Qué tipo de cambio es?                │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Cambio                      │ Tipo            │ Resultado  │
│  ─────────────────────────────┼─────────────────┼──────────  │
│  Agregar item                │ Estructural     │ x+=1, z=0  │
│  Eliminar item               │ Estructural     │ x+=1, z=0  │
│  Cambiar nombre de item      │ Estructural     │ x+=1, z=0  │
│  ─────────────────────────────┼─────────────────┼──────────  │
│  Cambiar precio              │ Características │ z+=1       │
│  Cambiar ingredientes        │ Características │ z+=1       │
│  Cambiar aliases             │ Características │ z+=1       │
│  Cambiar modifiable options  │ Características │ z+=1       │
│  ─────────────────────────────┼─────────────────┼──────────  │
│  Reordenar items             │ Ninguno         │ (sin cambio)│
│  Reordenar ingredientes      │ Ninguno         │ (sin cambio)│
│  Cambiar formato/espacios    │ Ninguno         │ (sin cambio)│
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Endpoints - Árbol Jerárquico Completo

```
API ROOT: http://localhost:6000

├── POST /menus
│   └─ Crear nuevo menú (v1.0 automático)
│      Body: {"items": [...]}
│      Response: {"menu_id": "..."}
│
├── GET /menus
│   └─ Listar todos los menús
│      Response: [{...}, {...}]
│
├── /menus/{menu_id}
│   │
│   ├── GET /menus/{menu_id}
│   │   └─ Obtener menú actual (versión actual)
│   │      Response: {"id": "...", "version": "x.z", ...}
│   │
│   ├── PUT /menus/{menu_id}
│   │   └─ Actualizar menú (versión calculada automáticamente)
│   │      Body: {"items": [...]}
│   │      Response: {"updated": true}
│   │
│   ├── DELETE /menus/{menu_id}
│   │   └─ Eliminar menú
│   │      Response: {"deleted": true}
│   │
│   ├── /menus/{menu_id}/history
│   │   └── GET /menus/{menu_id}/history
│   │       └─ Obtener historial completo
│   │          Response: [{version: "1.0", ...}, {version: "1.1", ...}]
│   │
│   ├── /menus/{menu_id}/versions
│   │   └── /menus/{menu_id}/versions/{version}
│   │       └── GET
│   │           └─ Obtener versión específica
│   │              Response: {"version": "1.0", ...}
│   │
│   └── /menus/{menu_id}/publish
│       └── POST /menus/{menu_id}/publish?prediction={true|false}
│           └─ Publicar menú a servicio externo
│              Response: {"status": "sent", ...}
```

---

## Timing - Línea de Tiempo Típica

```
10:00:00 - POST /menus
           └─ v1.0 creada

10:15:00 - PUT /menus/{id} (cambio precio)
           └─ v1.1 creada (15 min después)

10:30:00 - PUT /menus/{id} (cambio ingredientes)
           └─ v1.2 creada (15 min después)

11:00:00 - PUT /menus/{id} (agregar item)
           └─ v2.0 creada (30 min después)

11:30:00 - PUT /menus/{id} (cambio precio)
           └─ v2.1 creada (30 min después)

12:00:00 - PUT /menus/{id} (eliminar item)
           └─ v3.0 creada (30 min después)

12:00:00 - GET /menus/{id}/history
           └─ Retorna 6 versiones [v1.0, v1.1, v1.2, v2.0, v2.1, v3.0]
```

---

## Relación Between Tables

```
menus (Actual)  ←──────┐
   v3.0                │ Referencia
   items: [...]        │ (menu_id)
                       │
menus_versions (Historial)
   v1.0 ───────────────┘
   v1.1 ───────────────┘
   v1.2 ───────────────┘
   v2.0 ───────────────┘
   v2.1 ───────────────┘
   v3.0 ───────────────┘
```

---

## Validación - Estados Posibles

```
┌─────────────────────────────────────────────────────┐
│           ESTADOS DE UN MENÚ                        │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ESTADO          │ DESCRIPCIÓN                     │
│  ─────────────────┼──────────────────────────────  │
│  Creado          │ v1.0, tiene items               │
│  En Uso          │ vX.Z, puede ser cualquiera      │
│  Histórico       │ v1.0-v2.9, guardado             │
│  Pendiente       │ En proceso de cambio            │
│  Publicado       │ Enviado a servicio externo      │
│  Eliminado       │ Removido de 'menus'             │
│  Recuperable     │ Aún en 'menus_versions'         │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

**Diagrama generado:** Diciembre 8, 2025  
**Estado:** ✅ Actualizado y Completo
