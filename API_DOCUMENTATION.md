# Menu Management API - Documentación

## Propósito de la Aplicación

La **Menu Management API** es un servicio backend que permite gestionar menús de restaurantes. Proporciona funcionalidades completas de CRUD (Create, Read, Update, Delete) para menús, así como la capacidad de publicar menús a sistemas externos de predicción y procesamiento de lenguaje natural (NLU).

### Características Principales:
- ✅ Crear nuevos menús con validación de esquema
- ✅ Obtener un menú específico por ID
- ✅ Obtener todos los menús disponibles
- ✅ Actualizar menús existentes
- ✅ Eliminar menús
- ✅ Publicar menús a APIs externas (Predicción o NLU)
- ✅ Persistencia de datos en MongoDB

---

## Información Base de la API

**URL Base:** `http://localhost:6000`

**Formato de Datos:** JSON

**Base de Datos:** MongoDB (URI: `mongodb://localhost:27017`, Database: `menus_db`)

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

**Descripción:** Retorna una lista con todos los menús creados. Cada menú incluye su ID.

**Respuesta Exitosa:**
```json
[
  {
    "id": "507f1f77bcf86cd799439011",
    "client_id": "test_client",
    "franchise_id": "test_store",
    "locale": "es-CO",
    "version": 1,
    "items": [...]
  },
  {
    "id": "507f1f77bcf86cd799439012",
    "client_id": "another_client",
    "franchise_id": "another_store",
    "locale": "es-MX",
    "version": 1,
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

### 6. Publicar un Menú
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
1. POST /menus → Crear un nuevo menú
   Respuesta: { "menu_id": "..." }

2. GET /menus → Obtener todos los menús
   Respuesta: [{ "id": "...", "client_id": "...", ... }]

3. GET /menus/{menu_id} → Obtener detalles del menú
   Respuesta: { "id": "...", "client_id": "...", ... }

4. PUT /menus/{menu_id} → Actualizar el menú
   Respuesta: { "updated": true }

5. POST /menus/{menu_id}/publish?prediction=true → Publicar el menú
   Respuesta: { "status": "sent", "api_response": {...} }

6. DELETE /menus/{menu_id} → Eliminar el menú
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
