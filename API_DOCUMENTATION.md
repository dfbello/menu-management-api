# Menu Management API - Documentación

## Propósito de la Aplicación

La **Menu Management API** es un servicio backend que permite gestionar menús de restaurantes. Proporciona funcionalidades completas de CRUD (Create, Read, Update, Delete) para menús, así como la capacidad de publicar menús a sistemas externos de predicción y procesamiento de lenguaje natural (NLU).

### Características Principales:
- ✅ Crear nuevos menús con validación de esquema
- ✅ Obtener un menú específico por ID
- ✅ Obtener todos los menús disponibles
- ✅ Actualizar menús con versionado automático (x.z)
- ✅ Eliminar menús
- ✅ Consultar historial completo de versiones
- ✅ Recuperar versiones específicas de un menú
- ✅ Publicar menús a APIs externas (Predicción o NLU)
- ✅ Persistencia de datos en MongoDB con historial de cambios

---

## Información Base de la API

**URL Base:** `http://localhost:6000`

**Formato de Datos:** JSON

**Base de Datos:** MongoDB (URI: `mongodb://localhost:27017`, Database: `menus_db`)

---

## Sistema de Versionado (x.z)

La API implementa un sistema automático de versionado para rastrear cambios en los menús:

### Nomenclatura: `x.z`
- **x (versión mayor)**: Cambios estructurales
  - Se incrementa cuando se agregan items
  - Se incrementa cuando se eliminan items
  - Cuando x aumenta, z se reinicia a 0
  - Ejemplo: `1.5` → `2.0`

- **z (versión menor)**: Cambios en características
  - Se incrementa cuando cambian precios
  - Se incrementa cuando cambian ingredientes
  - Se incrementa cuando cambian aliases
  - Se incrementa cuando cambian opciones de modificación
  - Ejemplo: `1.0` → `1.1` → `1.2`

### Ejemplos de Versionado:
```
Menú creado: v1.0 (5 items)
↓ Cambio de precio en item
Menú actualizado: v1.1 (5 items, mismo contenido)
↓ Cambio de ingredientes
Menú actualizado: v1.2 (5 items, mismo contenido)
↓ Se agrega un nuevo item
Menú actualizado: v2.0 (6 items)
↓ Cambio de precio
Menú actualizado: v2.1 (6 items)
↓ Se elimina un item
Menú actualizado: v3.0 (5 items)
```

### Almacenamiento de Versiones

Cada versión se guarda en una colección separada (`menus_versions`) con:
- `version`: Número de versión (ej: "1.0")
- `created_at`: Timestamp de cuándo se creó
- `created_by`: Usuario que realizó el cambio
- Todos los datos del menú en esa versión

Esto permite:
- 📋 Acceder al historial completo de cambios
- 🔍 Ver exactamente qué cambió en cada versión
- ⏮️ Recuperar cualquier versión anterior
- 📊 Auditoría completa de cambios

---

## Endpoints

### 1. Crear un Menú
**Método:** `POST`  
**Ruta:** `/menus`  
**Status Code:** `201 Created`

**Descripción:** Crea un nuevo menú con los datos proporcionados. Valida el esquema antes de guardar.

**Body (JSON):**
```json
{
  "client_id": "test_client",
  "franchise_id": "test_store",
  "locale": "es-CO",
  "version": 1,
  "items": [
    {
      "name": "Picada Chili",
      "aliases": ["picada chili", "chili"],
      "ingredients": ["carne de res", "chorizo", "morcilla"],
      "price": 38000,
      "modifiable": {
        "removable": ["papas criollas"],
        "addable": ["guacamole"],
        "substitutable": [
          {
            "de": "carne de res",
            "por": ["cerdo"]
          }
        ]
      }
    }
  ]
}
```

**Respuesta Exitosa:**
```json
{
  "menu_id": "507f1f77bcf86cd799439011"
}
```

**Códigos de Error:**
- `400 Bad Request` - Si la validación del esquema falla

---

### 2. Obtener Todos los Menús
**Método:** `GET`  
**Ruta:** `/menus`  
**Status Code:** `200 OK`

**Descripción:** Retorna una lista con todos los menús creados. Cada menú incluye su **versión vigente actual** (la más reciente). Para ver el historial completo de versiones de un menú, usa el endpoint `/menus/<menu_id>/history`.

**Respuesta Exitosa:**
```json
[
  {
    "id": "507f1f77bcf86cd799439011",
    "client_id": "test_client",
    "franchise_id": "test_store",
    "locale": "es-CO",
    "version": 1.1,
    "items": [...]
  },
  {
    "id": "507f1f77bcf86cd799439012",
    "client_id": "another_client",
    "franchise_id": "another_store",
    "locale": "es-MX",
    "version": 2.0,
    "items": [...]
  }
]
```

---

### 3. Obtener un Menú por ID
**Método:** `GET`  
**Ruta:** `/menus/<menu_id>`  
**Status Code:** `200 OK` o `404 Not Found`

**Descripción:** Retorna los detalles de un menú específico identificado por su ID.

**Parámetros:**
- `menu_id` (path) - ID único del menú (MongoDB ObjectId como string)

**Respuesta Exitosa (200):**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "client_id": "test_client",
  "franchise_id": "test_store",
  "locale": "es-CO",
  "version": 1,
  "items": [
    {
      "name": "Picada Chili",
      "aliases": ["picada chili", "chili"],
      "ingredients": ["carne de res", "chorizo", "morcilla"],
      "price": 38000,
      "modifiable": {...}
    }
  ]
}
```

**Respuesta de Error (404):**
```json
{
  "error": "Not found"
}
```

---

### 4. Actualizar un Menú
**Método:** `PUT`  
**Ruta:** `/menus/<menu_id>`  
**Status Code:** `200 OK`, `400 Bad Request`, o `404 Not Found`

**Descripción:** Actualiza los datos de un menú existente. Valida el esquema de los nuevos datos.

**Parámetros:**
- `menu_id` (path) - ID único del menú

**Body (JSON):** Los campos a actualizar (validados contra el esquema)
```json
{
  "version": 2,
  "items": [...]
}
```

**Respuesta Exitosa (200):**
```json
{
  "updated": true
}
```

**Respuestas de Error:**
- `404 Not Found` - Si el menú no existe
- `400 Bad Request` - Si la validación del esquema falla

---

### 5. Eliminar un Menú
**Método:** `DELETE`  
**Ruta:** `/menus/<menu_id>`  
**Status Code:** `200 OK` o `404 Not Found`

**Descripción:** Elimina un menú de la base de datos.

**Parámetros:**
- `menu_id` (path) - ID único del menú

**Respuesta Exitosa (200):**
```json
{
  "deleted": true
}
```

**Respuesta de Error (404):**
```json
{
  "error": "Not found"
}
```

---

### 6. Obtener Historial de Versiones
**Método:** `GET`  
**Ruta:** `/menus/<menu_id>/history`  
**Status Code:** `200 OK` o `404 Not Found`

**Descripción:** Retorna **todas las versiones** de un menú (historial completo) en orden cronológico ascendente. Esto incluye tanto la versión vigente como todas las versiones anteriores del menú.

**Parámetros:**
- `menu_id` (path) - ID único del menú

**Respuesta Exitosa (200):**
```json
[
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": 1.0,
    "client_id": "test_client",
    "franchise_id": "test_store",
    "locale": "es-CO",
    "items": [...],
    "created_at": "2025-12-08T10:30:00.000Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": 1.1,
    "client_id": "test_client",
    "franchise_id": "test_store",
    "locale": "es-CO",
    "items": [...],
    "created_at": "2025-12-08T11:15:00.000Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": 2.0,
    "client_id": "test_client",
    "franchise_id": "test_store",
    "locale": "es-CO",
    "items": [...],
    "created_at": "2025-12-08T14:45:00.000Z",
    "created_by": "system"
  }
]
```

**Respuesta de Error (404):**
```json
{
  "error": "No history found for this menu"
}
```

---

### 7. Obtener una Versión Específica
**Método:** `GET`  
**Ruta:** `/menus/<menu_id>/versions/<version>`  
**Status Code:** `200 OK` o `404 Not Found`

**Descripción:** Retorna **una versión específica** de un menú desde el historial. Útil para ver cómo era el menú en un punto anterior en el tiempo.

**Parámetros:**
- `menu_id` (path) - ID único del menú
- `version` (path) - Número de versión (ej: `1.0`, `1.5`, `2.1`, etc.) como decimal

**Ejemplo de Uso:**
```
GET /menus/507f1f77bcf86cd799439011/versions/1.5
```

**Respuesta Exitosa (200):**
```json
{
  "menu_id": "507f1f77bcf86cd799439011",
  "version": 1.5,
  "client_id": "test_client",
  "franchise_id": "test_store",
  "locale": "es-CO",
  "items": [...],
  "created_at": "2025-12-08T13:20:00.000Z",
  "created_by": "system"
}
```

**Respuesta de Error (404):**
```json
{
  "error": "Version not found"
}
```

---

### 8. Publicar un Menú
**Método:** `POST`  
**Ruta:** `/menus/<menu_id>/publish`  
**Status Code:** `200 OK` o `404 Not Found`

**Descripción:** Publica un menú a un sistema externo (API de Predicción o NLU). Valida que el menú exista antes de publicar.

**Parámetros:**
- `menu_id` (path) - ID único del menú
- `prediction` (query) - Booleano (`true` o `false`)
  - `true` → Envía a API de Predicción (`http://localhost:5000/menu/update`)
  - `false` → Envía a API NLU (`http://localhost:8000/train`)

**Ejemplo de Uso:**
```
POST /menus/507f1f77bcf86cd799439011/publish?prediction=true
```

**Respuesta Exitosa (200):**
```json
{
  "status": "sent",
  "api_response": {
    "message": "Menu processed successfully"
  }
}
```

**Respuesta de Fallo en Publicación:**
```json
{
  "status": "failed",
  "error": "Connection refused"
}
```

**Respuesta de Error (404):**
```json
{
  "error": "Not found"
}
```

**Respuesta de Error (400 - Parámetro faltante):**
```json
{
  "error": "Missing 'prediction' parameter"
}
```

---

## Estructura del Modelo de Datos

### Menú (Menu)
```json
{
  "id": "string (MongoDB ObjectId)",
  "client_id": "string",
  "franchise_id": "string",
  "locale": "string (ej: es-CO, es-MX, en-US)",
  "version": "number",
  "items": [
    {
      "name": "string",
      "aliases": ["string"],
      "ingredients": ["string"],
      "price": "number",
      "modifiable": {
        "removable": ["string"],
        "addable": ["string"],
        "substitutable": [
          {
            "de": "string",
            "por": ["string"]
          }
        ]
      }
    }
  ]
}
```

---

## Códigos de Estado HTTP

| Código | Significado | Casos de Uso |
|--------|-------------|--------------|
| **200** | OK | GET, PUT exitosos; DELETE exitosos |
| **201** | Created | POST exitoso (crear menú) |
| **400** | Bad Request | Validación fallida en esquema; parámetros faltantes |
| **404** | Not Found | Menú no encontrado en GET, PUT o DELETE |

---

## Manejo de Errores

Todos los errores retornan un objeto JSON con la siguiente estructura:
```json
{
  "error": "Descripción del error"
}
```

---

## Integración con Servicios Externos

La API puede publicar menús a dos servicios externos:

1. **API de Predicción** (`http://localhost:5000/menu/update`)
   - Se usa cuando `prediction=true`
   - Endpoint: `POST /menu/update`

2. **API NLU** (`http://localhost:8000/train`)
   - Se usa cuando `prediction=false`
   - Endpoint: `POST /train`

Ambos reciben el payload:
```json
{
  "menu": {
    "id": "...",
    "client_id": "...",
    ...
  }
}
```

---

## Notas para el Frontend

- **Timeout:** Las peticiones a servicios externos tienen un timeout de 5 segundos
- **Validación:** El backend valida el esquema de menús. Asegúrate de enviar datos correctos
- **IDs:** Los IDs de menú son strings que representan ObjectIds de MongoDB
- **Headers:** Asegúrate de enviar `Content-Type: application/json` en requests con body

---

## Ejemplo de Flujo Completo

```
1. POST /menus → Crear un nuevo menú (v1.0)
   Respuesta: { "menu_id": "507f..." }

2. GET /menus → Obtener todos los menús
   Respuesta: [{ "id": "...", "version": 1.0, ... }]

3. GET /menus/507f... → Obtener detalles del menú (v1.0 vigente)
   Respuesta: { "id": "...", "version": 1.0, ... }

4. PUT /menus/507f... → Cambiar precio (z += 1, v1.0 → v1.1)
   Respuesta: { "updated": true }

5. GET /menus/507f.../history → Ver TODAS las versiones (historial completo)
   Respuesta: [
     { "version": 1.0, "created_at": "...", ... },
     { "version": 1.1, "created_at": "...", ... }
   ]

6. GET /menus/507f.../versions/1.0 → Ver versión anterior específica
   Respuesta: { "version": 1.0, "items": [...] }

7. PUT /menus/507f... → Agregar item (x += 1, v1.1 → v2.0)
   Respuesta: { "updated": true }

8. GET /menus/507f... → Obtener menú actualizado (v2.0 vigente)
   Respuesta: { "id": "...", "version": 2.0, ... }

9. POST /menus/507f.../publish?prediction=true → Publicar v2.0 vigente
   Respuesta: { "status": "sent", "api_response": {...} }

10. DELETE /menus/507f... → Eliminar el menú (y su historial)
    Respuesta: { "deleted": true }
```

---

## Variables de Configuración

Las siguientes variables se definen en `config.py`:

```python
PREDICTION_API_URL = "http://localhost:5000/menu/update"
NLU_API_URL = "http://localhost:8000/train"
MONGO_URI = "mongodb://localhost:27017"
MONGO_DB_NAME = "menus_db"
MONGO_COLLECTION = "menus"
```

Puedes modificarlas según tus necesidades de deployment.
