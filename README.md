# Parcial Corte 2 — Cafetería U. Sabana: Fase de Analítica
### Programación y Decisiones 2026-1 · Universidad de La Sabana — EICEA

---

## Estructura del Repositorio

```
📁 cafeteria_parcial2/
├── 📓 parcial_corte_2_cafeteria.ipynb   ← Notebook principal documentado
├── 🐍 generar_datos.py                  ← BONO POO: genera los CSV sucios
├── 🐍 limpieza.py                       ← BONO POO: limpieza y normalización
├── 🐍 base_datos.py                     ← BONO POO: migración SQLite y CRUD
├── 🐍 main.py                           ← BONO POO: orquestador del pipeline
│
├── 📄 parcial_2_productos_sucios.csv    ← Dataset original (sucio)
├── 📄 parcial_2_clientes_sucios.csv     ← Dataset original (sucio)
├── 📄 parcial_2_proveedores_sucios.csv  ← Dataset original (sucio)
│
├── 📄 parcial_2_productos_limpios.csv   ← Dataset procesado (limpio)
├── 📄 parcial_2_clientes_limpios.csv    ← Dataset procesado (limpio)
├── 📄 parcial_2_proveedores_limpios.csv ← Dataset procesado (limpio)
│
└── 🗄️  parcial_2_cafeteria.db           ← Base de datos SQLite (4 tablas, FK activas)
```

---

## Paso a Paso de la Solución

### FASE 1 — Generación de Archivos CSV Sucios

Se ejecuta `generar_datos.py` (o la celda del notebook) para escribir los 3 archivos CSV con datos sucios: precios con `$`, columnas combinadas (e.g., `"Café Tostao - Bebida"`), nulos en stock y teléfonos, y edades redundantes.

### FASE 2 — Limpieza y Normalización con Pandas

Los 3 DataFrames son procesados por clases especializadas en `limpieza.py`:

| Forma Normal | Problema | Solución |
|---|---|---|
| **1NF** | `producto_categoria`, `cliente_tipo` y `empresa_ciudad` contienen dos valores en una sola celda | Se separan en columnas atómicas con `.str.split(" - ", n=1, expand=True)` |
| **2NF** | Todos los atributos dependen completamente de la PK | Verificado, sin cambios necesarios |
| **3NF** | `edad` en clientes es derivada de `fecha_nacimiento` | Se elimina `edad` para evitar la dependencia transitiva |

Adicionalmente:
- Se eliminan los `$` de los precios y se convierten a `float`.
- Los textos se estandarizan con `.str.title()`.
- Los nulos en `stock` → `0`; en `email` y `telefono` → `"No Registra"`.
- Las fechas faltantes se rellenan con la fecha actual.

Los DataFrames limpios se exportan a sus respectivos CSV.

### FASE 3 — Migración a SQLite

La clase `GestorBaseDatos` en `base_datos.py`:
1. Abre la conexión a `parcial_2_cafeteria.db` con `PRAGMA foreign_keys = ON`.
2. Crea cada tabla con su esquema explícito (declarando la `PRIMARY KEY`) usando `sqlite3`.
3. Carga los datos con `pandas.to_sql(if_exists="append")`.

Tablas creadas: `productos`, `clientes`, `proveedores`.

### FASE 4 — Arquitectura SQL y Operaciones CRUD

Se crea la tabla `ventas` con las siguientes llaves:

```sql
CREATE TABLE ventas (
    id_venta       INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente     INTEGER NOT NULL REFERENCES clientes(id_cliente),
    id_producto    INTEGER NOT NULL REFERENCES productos(id_producto),
    nit_proveedor  INTEGER NOT NULL REFERENCES proveedores(nit_proveedor),
    cantidad       INTEGER NOT NULL,
    total_venta    REAL    NOT NULL,
    fecha_venta    TEXT    NOT NULL
);
```

**CRUD ejecutado:**

| Operación | Descripción |
|---|---|
| `INSERT` | 5 ventas insertadas respetando FK |
| `SELECT + JOIN` | Nombre del cliente, nombre del producto y total de venta |
| `UPDATE` | Se actualiza `cantidad` y `total_venta` de `id_venta = 1` |
| `DELETE` | Se elimina la venta con `id_venta = 3` |

### BONO — Modularización con POO (+1.0)

El proyecto está completamente modularizado en 4 archivos `.py` usando **Programación Orientada a Objetos**:

- `LimpiadorProductos`, `LimpiadorClientes`, `LimpiadorProveedores` en `limpieza.py` — cada uno con métodos `.cargar()`, `.limpiar()`, `.exportar()` encadenables (patrón *method chaining*).
- `GestorBaseDatos` en `base_datos.py` — encapsula la conexión, migración y todas las operaciones CRUD.
- `main.py` orquesta el pipeline completo con una sola llamada a `main()`.

Para ejecutar todo el proyecto desde la terminal:

```bash
python main.py
```

---

*"Los datos limpios son la materia prima de las buenas decisiones."*
