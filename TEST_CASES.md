# 🧪 Casos de Prueba - Versionado x.z

## Preparación

### Base de Datos Limpia
Antes de ejecutar las pruebas, limpia las colecciones (opcional):

```bash
# Desde MongoDB shell o cliente
db.menus.deleteMany({})
db.menus_versions.deleteMany({})
```

---

## Casos de Prueba

### ✅ Caso 1: Crear Menú Inicial (v1.0)

**Petición:**
```bash
POST http://localhost:6000/menus
Content-Type: application/json

{
  "client_id": "restaurant_test",
  "franchise_id": "branch_main",
  "locale": "es-CO",
  "items": [
    {
      "name": "Picada Chili",
      "aliases": ["picada chili", "chili"],
      "ingredients": ["carne de res", "chorizo", "morcilla"],
      "price": 38000,
      "modifiable": {
        "removable": ["papas criollas"],
        "addable": ["guacamole"],
        "substitutable": [{"de": "carne de res", "por": ["cerdo"]}]
      }
    },
    {
      "name": "Hamburguesa Suprema",
      "aliases": ["hamburguesa suprema", "suprema"],
      "ingredients": ["carne 150g", "queso cheddar", "tocineta"],
      "price": 25000,
      "modifiable": {
        "removable": ["lechuga"],
        "addable": ["jalapeños"],
        "substitutable": []
      }
    }
  ]
}
```

**Respuesta Esperada:**
```json
{
  "menu_id": "507f1f77bcf86cd799439011"
}
```

**Status:** 201 Created

**Verificación:**
```bash
# En MongoDB:
db.menus.findOne() 
# Debe tener "version": "1.0"

db.menus_versions.countDocuments() 
# Debe ser 1
```

---

### ✅ Caso 2: Cambiar Precio (v1.0 → v1.1)

**Petición:**
```bash
PUT http://localhost:6000/menus/507f1f77bcf86cd799439011
Content-Type: application/json

{
  "client_id": "restaurant_test",
  "franchise_id": "branch_main",
  "locale": "es-CO",
  "items": [
    {
      "name": "Picada Chili",
      "aliases": ["picada chili", "chili"],
      "ingredients": ["carne de res", "chorizo", "morcilla"],
      "price": 40000,  ← CAMBIO: 38000 → 40000
      "modifiable": {
        "removable": ["papas criollas"],
        "addable": ["guacamole"],
        "substitutable": [{"de": "carne de res", "por": ["cerdo"]}]
      }
    },
    {
      "name": "Hamburguesa Suprema",
      "aliases": ["hamburguesa suprema", "suprema"],
      "ingredients": ["carne 150g", "queso cheddar", "tocineta"],
      "price": 25000,
      "modifiable": {
        "removable": ["lechuga"],
        "addable": ["jalapeños"],
        "substitutable": []
      }
    }
  ]
}
```

**Respuesta Esperada:**
```json
{
  "updated": true
}
```

**Status:** 200 OK

**Verificación:**
```bash
# GET /menus/507f1f77bcf86cd799439011
# Debe retornar "version": "1.1"

# En MongoDB:
db.menus_versions.countDocuments() 
# Debe ser 2 (v1.0 y v1.1)
```

---

### ✅ Caso 3: Cambiar Ingredientes (v1.1 → v1.2)

**Petición:**
```bash
PUT http://localhost:6000/menus/507f1f77bcf86cd799439011
Content-Type: application/json

{
  "client_id": "restaurant_test",
  "franchise_id": "branch_main",
  "locale": "es-CO",
  "items": [
    {
      "name": "Picada Chili",
      "aliases": ["picada chili", "chili"],
      "ingredients": ["carne de res", "chorizo", "morcilla", "papas criollas", "arepa"],  ← CAMBIO
      "price": 40000,
      "modifiable": {
        "removable": ["papas criollas"],
        "addable": ["guacamole"],
        "substitutable": [{"de": "carne de res", "por": ["cerdo"]}]
      }
    },
    {
      "name": "Hamburguesa Suprema",
      "aliases": ["hamburguesa suprema", "suprema"],
      "ingredients": ["carne 150g", "queso cheddar", "tocineta"],
      "price": 25000,
      "modifiable": {
        "removable": ["lechuga"],
        "addable": ["jalapeños"],
        "substitutable": []
      }
    }
  ]
}
```

**Respuesta Esperada:**
```json
{
  "updated": true
}
```

**Status:** 200 OK

**Verificación:**
```bash
# GET /menus/507f1f77bcf86cd799439011
# Debe retornar "version": "1.2"

# En MongoDB:
db.menus_versions.countDocuments() 
# Debe ser 3 (v1.0, v1.1, v1.2)
```

---

### ✅ Caso 4: Agregar Nuevo Item (v1.2 → v2.0)

**Petición:**
```bash
PUT http://localhost:6000/menus/507f1f77bcf86cd799439011
Content-Type: application/json

{
  "client_id": "restaurant_test",
  "franchise_id": "branch_main",
  "locale": "es-CO",
  "items": [
    {
      "name": "Picada Chili",
      "aliases": ["picada chili", "chili"],
      "ingredients": ["carne de res", "chorizo", "morcilla", "papas criollas", "arepa"],
      "price": 40000,
      "modifiable": {
        "removable": ["papas criollas"],
        "addable": ["guacamole"],
        "substitutable": [{"de": "carne de res", "por": ["cerdo"]}]
      }
    },
    {
      "name": "Hamburguesa Suprema",
      "aliases": ["hamburguesa suprema", "suprema"],
      "ingredients": ["carne 150g", "queso cheddar", "tocineta"],
      "price": 25000,
      "modifiable": {
        "removable": ["lechuga"],
        "addable": ["jalapeños"],
        "substitutable": []
      }
    },
    {
      "name": "Wrap de Pollo",  ← NUEVO ITEM
      "aliases": ["wrap de pollo", "wrap mexicano"],
      "ingredients": ["pollo en tiras", "cebolla", "frijoles negros", "tortilla"],
      "price": 23000,
      "modifiable": {
        "removable": ["cebolla"],
        "addable": ["queso cheddar"],
        "substitutable": []
      }
    }
  ]
}
```

**Respuesta Esperada:**
```json
{
  "updated": true
}
```

**Status:** 200 OK

**Verificación:**
```bash
# GET /menus/507f1f77bcf86cd799439011
# Debe retornar "version": "2.0" (z reiniciado a 0)
# Items: 3

# En MongoDB:
db.menus_versions.countDocuments() 
# Debe ser 4 (v1.0, v1.1, v1.2, v2.0)
```

**⚠️ Nota:** z se reinició a 0 porque x se incrementó (cambio estructural)

---

### ✅ Caso 5: Cambiar Precio Después de Agregar (v2.0 → v2.1)

**Petición:**
```bash
PUT http://localhost:6000/menus/507f1f77bcf86cd799439011
Content-Type: application/json

{
  "client_id": "restaurant_test",
  "franchise_id": "branch_main",
  "locale": "es-CO",
  "items": [
    {
      "name": "Picada Chili",
      "aliases": ["picada chili", "chili"],
      "ingredients": ["carne de res", "chorizo", "morcilla", "papas criollas", "arepa"],
      "price": 42000,  ← CAMBIO: 40000 → 42000
      "modifiable": {
        "removable": ["papas criollas"],
        "addable": ["guacamole"],
        "substitutable": [{"de": "carne de res", "por": ["cerdo"]}]
      }
    },
    {
      "name": "Hamburguesa Suprema",
      "aliases": ["hamburguesa suprema", "suprema"],
      "ingredients": ["carne 150g", "queso cheddar", "tocineta"],
      "price": 25000,
      "modifiable": {
        "removable": ["lechuga"],
        "addable": ["jalapeños"],
        "substitutable": []
      }
    },
    {
      "name": "Wrap de Pollo",
      "aliases": ["wrap de pollo", "wrap mexicano"],
      "ingredients": ["pollo en tiras", "cebolla", "frijoles negros", "tortilla"],
      "price": 23000,
      "modifiable": {
        "removable": ["cebolla"],
        "addable": ["queso cheddar"],
        "substitutable": []
      }
    }
  ]
}
```

**Respuesta Esperada:**
```json
{
  "updated": true
}
```

**Status:** 200 OK

**Verificación:**
```bash
# GET /menus/507f1f77bcf86cd799439011
# Debe retornar "version": "2.1" (z incrementado de 0 a 1)

# En MongoDB:
db.menus_versions.countDocuments() 
# Debe ser 5
```

---

### ✅ Caso 6: Eliminar un Item (v2.1 → v3.0)

**Petición:**
```bash
PUT http://localhost:6000/menus/507f1f77bcf86cd799439011
Content-Type: application/json

{
  "client_id": "restaurant_test",
  "franchise_id": "branch_main",
  "locale": "es-CO",
  "items": [
    {
      "name": "Picada Chili",
      "aliases": ["picada chili", "chili"],
      "ingredients": ["carne de res", "chorizo", "morcilla", "papas criollas", "arepa"],
      "price": 42000,
      "modifiable": {
        "removable": ["papas criollas"],
        "addable": ["guacamole"],
        "substitutable": [{"de": "carne de res", "por": ["cerdo"]}]
      }
    },
    {
      "name": "Hamburguesa Suprema",
      "aliases": ["hamburguesa suprema", "suprema"],
      "ingredients": ["carne 150g", "queso cheddar", "tocineta"],
      "price": 25000,
      "modifiable": {
        "removable": ["lechuga"],
        "addable": ["jalapeños"],
        "substitutable": []
      }
    }
    ← Wrap de Pollo ELIMINADO
  ]
}
```

**Respuesta Esperada:**
```json
{
  "updated": true
}
```

**Status:** 200 OK

**Verificación:**
```bash
# GET /menus/507f1f77bcf86cd799439011
# Debe retornar "version": "3.0" (x incrementado, z reiniciado)
# Items: 2

# En MongoDB:
db.menus_versions.countDocuments() 
# Debe ser 6
```

---

### ✅ Caso 7: Consultar Historial Completo

**Petición:**
```bash
GET http://localhost:6000/menus/507f1f77bcf86cd799439011/history
```

**Respuesta Esperada:**
```json
[
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "1.0",
    "client_id": "restaurant_test",
    "items": [2 items],
    "created_at": "2025-12-08T10:00:00Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "1.1",
    "items": [2 items, precio Picada actualizado],
    "created_at": "2025-12-08T10:15:00Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "1.2",
    "items": [2 items, Picada con más ingredientes],
    "created_at": "2025-12-08T10:30:00Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "2.0",
    "items": [3 items, Wrap agregado],
    "created_at": "2025-12-08T11:00:00Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "2.1",
    "items": [3 items, Picada precio actualizado],
    "created_at": "2025-12-08T11:30:00Z",
    "created_by": "system"
  },
  {
    "menu_id": "507f1f77bcf86cd799439011",
    "version": "3.0",
    "items": [2 items, Wrap eliminado],
    "created_at": "2025-12-08T12:00:00Z",
    "created_by": "system"
  }
]
```

**Status:** 200 OK

---

### ✅ Caso 8: Consultar Versión Específica (v1.2)

**Petición:**
```bash
GET http://localhost:6000/menus/507f1f77bcf86cd799439011/versions/1.2
```

**Respuesta Esperada:**
```json
{
  "id": "507f1f77bcf86cd799439011",
  "menu_id": "507f1f77bcf86cd799439011",
  "version": "1.2",
  "client_id": "restaurant_test",
  "franchise_id": "branch_main",
  "locale": "es-CO",
  "items": [
    {
      "name": "Picada Chili",
      "ingredients": ["carne de res", "chorizo", "morcilla", "papas criollas", "arepa"],
      "price": 40000,
      "aliases": ["picada chili", "chili"],
      "modifiable": {
        "removable": ["papas criollas"],
        "addable": ["guacamole"],
        "substitutable": [{"de": "carne de res", "por": ["cerdo"]}]
      }
    },
    {
      "name": "Hamburguesa Suprema",
      "ingredients": ["carne 150g", "queso cheddar", "tocineta"],
      "price": 25000,
      "aliases": ["hamburguesa suprema", "suprema"],
      "modifiable": {
        "removable": ["lechuga"],
        "addable": ["jalapeños"],
        "substitutable": []
      }
    }
  ],
  "created_at": "2025-12-08T10:30:00Z",
  "created_by": "system"
}
```

**Status:** 200 OK

---

### ✅ Caso 9: Error - Versión No Existe

**Petición:**
```bash
GET http://localhost:6000/menus/507f1f77bcf86cd799439011/versions/5.0
```

**Respuesta Esperada:**
```json
{
  "error": "Version not found"
}
```

**Status:** 404 Not Found

---

### ✅ Caso 10: Error - Menú No Existe

**Petición:**
```bash
GET http://localhost:6000/menus/507f1f77bcf86cd799439999/history
```

**Respuesta Esperada:**
```json
{
  "error": "No history found for this menu"
}
```

**Status:** 404 Not Found

---

## Checklist de Validación

Después de ejecutar todos los casos:

- [ ] v1.0 creada correctamente
- [ ] v1.1 cambio de precio (z incrementado)
- [ ] v1.2 cambio de características (z incrementado)
- [ ] v2.0 agregar item (x incrementado, z = 0)
- [ ] v2.1 cambio de precio (z incrementado)
- [ ] v3.0 eliminar item (x incrementado, z = 0)
- [ ] Historial completo tiene 6 versiones
- [ ] Cada versión tiene timestamp diferente
- [ ] Versión específica retorna datos correctos
- [ ] Errores 404 funcionan correctamente

---

## Ejecución Recomendada

```bash
# Terminal 1: Ejecutar API
cd c:\Users\david\Documents\unal\TG\menu-api\menu-management-api
python app.py

# Terminal 2: Ejecutar pruebas (con curl o Postman)
# Usar los casos de arriba

# Terminal 3: Verificar MongoDB (opcional)
mongosh
use menus_db
db.menus.find()
db.menus_versions.find()
```

---

## Herramientas Recomendadas

- **Postman:** Para pruebas manuales
- **curl:** Para pruebas desde terminal
- **MongoDB Compass:** Para visualizar BD
- **VS Code REST Client:** Extension para pruebas en editor

---

## Notas Importantes

⚠️ No envíes el campo `version` en PUT requests - se calcula automáticamente  
⚠️ El `created_at` se genera automáticamente en backend  
⚠️ El `created_by` por ahora es "system" - puedes extenderlo para incluir usuario real  
⚠️ Los IDs de items (como "menu_id") son ObjectIds de MongoDB convertidos a string  
