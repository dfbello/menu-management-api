# 🎯 Quick Reference - Sistema de Versionado x.z

## Nomenclatura Rápida

```
x.z
├── x = Versión Mayor (cambios estructurales)
│   ├── +1 cuando se agregan items
│   └── +1 cuando se eliminan items
│
└── z = Versión Menor (cambios en características)
    ├── +1 cuando cambia precio
    ├── +1 cuando cambian ingredientes
    ├── +1 cuando cambian aliases
    └── +1 cuando cambian opciones de modificación
```

---

## Tabla de Cambios

| Acción | Cambio | Ejemplo |
|--------|--------|---------|
| Crear menú | - | v1.0 |
| Cambiar precio | z += 1 | 1.0 → 1.1 |
| Cambiar ingredientes | z += 1 | 1.0 → 1.1 |
| Cambiar características | z += 1 | 1.0 → 1.1 |
| **Agregar item** | **x += 1, z = 0** | **1.5 → 2.0** |
| **Eliminar item** | **x += 1, z = 0** | **2.3 → 3.0** |

---

## Endpoints

### Operaciones CRUD
```bash
POST   /menus                      # Crear (v1.0 automático)
GET    /menus                      # Listar todos
GET    /menus/{id}                 # Obtener uno (versión actual)
PUT    /menus/{id}                 # Actualizar (versión calculada)
DELETE /menus/{id}                 # Eliminar
```

### Versionado (NUEVO)
```bash
GET    /menus/{id}/history         # Ver historial completo
GET    /menus/{id}/versions/{v}    # Ver versión específica
```

### Publicación
```bash
POST   /menus/{id}/publish?prediction=true/false
```

---

## Flujo de Actualización

```
1. Envía PUT /menus/{id} con nuevos datos
                    ↓
2. Backend obtiene menú actual
                    ↓
3. Compara items nuevo vs antiguo
                    ↓
4. Detecta: ¿Cambio estructural o de características?
                    ↓
5. Calcula nueva versión automáticamente
                    ↓
6. Guarda en BD (menus + menus_versions)
                    ↓
7. Retorna: { "updated": true }

✨ El usuario NO necesita controlar versiones
```

---

## Ejemplos Rápidos

### Crear
```bash
curl -X POST http://localhost:6000/menus \
  -H "Content-Type: application/json" \
  -d '{"client_id":"x","items":[...]}'

# Respuesta: {"menu_id":"507f..."}
# Versión: 1.0 (automático)
```

### Actualizar (Cambio de Precio)
```bash
curl -X PUT http://localhost:6000/menus/507f... \
  -H "Content-Type: application/json" \
  -d '{"items":[{...,"price":40000,...}]}'

# Respuesta: {"updated":true}
# Versión antigua: 1.0
# Versión nueva: 1.1 (automático, z incrementado)
```

### Actualizar (Agregar Item)
```bash
curl -X PUT http://localhost:6000/menus/507f... \
  -H "Content-Type: application/json" \
  -d '{"items":[...(anterior)...,{new_item}]}'

# Respuesta: {"updated":true}
# Versión antigua: 1.1
# Versión nueva: 2.0 (automático, x incrementado, z=0)
```

### Ver Historial
```bash
curl http://localhost:6000/menus/507f.../history

# Respuesta: [
#   {"version":"1.0","items":[...],...},
#   {"version":"1.1","items":[...],...},
#   {"version":"2.0","items":[...],...}
# ]
```

### Ver Versión Específica
```bash
curl http://localhost:6000/menus/507f.../versions/1.0

# Respuesta: {"version":"1.0","items":[...],...}
```

---

## Base de Datos

### Colección `menus` (Versión Actual)
```javascript
{
  _id: ObjectId,
  version: "2.1",           // ← Versión actual
  client_id: "...",
  items: [...],
  ...
}
```

### Colección `menus_versions` (Historial)
```javascript
{
  menu_id: ObjectId,        // ← Referencia
  version: "1.0",
  client_id: "...",
  items: [...],
  created_at: timestamp,
  created_by: "system"
}
```

---

## Checklist de Desarrollo

### Crear Feature
- [ ] Agregar menú inicial → v1.0 automático
- [ ] Verificar en BD con version=1.0
- [ ] Verificar en menus_versions

### Actualizar Precio
- [ ] Cambiar precio de un item
- [ ] Verificar versión → v1.1
- [ ] Verificar ambas versiones en BD

### Agregar Item
- [ ] Agregar nuevo item a menú
- [ ] Verificar versión → v2.0 (z reiniciado)
- [ ] Verificar historial tiene v1.0, v1.1, v2.0

### Eliminar Item
- [ ] Eliminar un item
- [ ] Verificar versión → v3.0 (x incrementado)
- [ ] Verificar cantidad de items disminuyó

### Consultar Historial
- [ ] GET /menus/{id}/history retorna array ordenado
- [ ] Cada versión tiene timestamp diferente
- [ ] Ordenadas de más antigua a más reciente

### Recuperar Versión
- [ ] GET /menus/{id}/versions/1.5 retorna datos correctos
- [ ] GET con versión no existente retorna 404

---

## Reglas Importantes

### ✅ Haz
```
✅ PUT /menus/id con items nuevos
✅ El backend calcula automáticamente la versión
✅ Accede a historial con /history
✅ Recupera versiones con /versions/{v}
```

### ❌ No Hagas
```
❌ NO envíes "version" en PUT request
❌ NO intentes modificar versión manualmente
❌ NO esperes que versión sea 1.2.3 (solo x.z)
❌ NO confundas con timestamp (createdAt ≠ version)
```

---

## Casos de Uso Comunes

### Use Case 1: Auditoría
```
Cliente quiere ver qué cambió en su menú histórico

Solución:
GET /menus/{id}/history
→ Recibe todas las versiones con timestamps
```

### Use Case 2: Rollback
```
Cliente quiere volver a versión anterior

Solución:
1. GET /menus/{id}/versions/1.0
2. PUT /menus/{id} con datos de v1.0
→ Crea nueva versión (v3.0) con contenido de v1.0
```

### Use Case 3: Comparación
```
Cliente quiere comparar dos versiones

Solución:
GET /menus/{id}/versions/1.0
GET /menus/{id}/versions/2.0
→ Compara en frontend
```

### Use Case 4: API Externa
```
Servicio externo quiere saber si hubo cambios

Solución:
Incluye "version" en payload
→ Servicio detecta versión diferente = cambios
```

---

## Documentos de Referencia

| Documento | Usar Cuando |
|-----------|-------------|
| `API_DOCUMENTATION.md` | Necesitas documentación completa de endpoints |
| `VERSIONING_GUIDE.md` | Necesitas entender el sistema de versionado en detalle |
| `TEST_CASES.md` | Quieres ejecutar pruebas o entender casos reales |
| `IMPLEMENTATION_SUMMARY.md` | Necesitas entender la implementación técnica |
| `IMPLEMENTATION_REPORT.md` | Necesitas un resumen ejecutivo |
| **QUICK_REFERENCE.md** | ← Estás aquí (para referencia rápida) |

---

## Troubleshooting Rápido

### ¿Por qué versión sigue siendo 1.0?
```
→ Comparación no detectó cambios
→ Verifica que items realmente cambieron
→ Comprueba que no sea solo orden diferente
```

### ¿Por qué versión saltó de 1.5 a 2.0?
```
→ Agregaste o eliminaste un item
→ Es un cambio estructural (x se incrementa, z=0)
→ Comportamiento correcto ✓
```

### ¿No encuentro una versión en /history?
```
→ GET /menus/{id}/history lista el historial
→ Si no aparece, actualiza PUT y verifica de nuevo
→ Versiones antiguas están en menus_versions
```

### ¿Cómo sé qué cambió entre versiones?
```
→ Obtén v1.0 con GET /versions/1.0
→ Obtén v1.1 con GET /versions/1.1
→ Compara campos en frontend (diff manual)
→ Futura: agregar endpoint /diff/{v1}/{v2}
```

---

## Performance

| Operación | Tiempo Esperado |
|-----------|-----------------|
| Crear menú | < 50ms |
| Actualizar | < 100ms |
| GET historial | < 200ms |
| GET versión | < 50ms |

💡 Con BD local: más rápido  
💡 Con BD remota: puede ser más lento

---

## Limitaciones Actuales

| Limitación | Solución Futura |
|------------|-----------------|
| `created_by` es siempre "system" | Agregar user_id en contexto |
| No hay descripción del cambio | Agregar change_description |
| No hay diff automático | Agregar endpoint /diff |
| No hay rollback automático | Agregar endpoint /restore |
| No hay versionado de sub-items | Considerar x.y.z si necesario |

---

## Links Útiles

- Backend: `c:\Users\david\Documents\unal\TG\menu-api\menu-management-api\`
- API Base: `http://localhost:6000`
- MongoDB: `mongodb://localhost:27017`

---

**Última actualización:** Diciembre 8, 2025  
**Versión:** 1.0
