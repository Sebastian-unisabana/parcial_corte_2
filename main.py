"""
main.py
=======
Punto de entrada principal del proyecto.
Orquesta el pipeline completo:
    FASE 1 → Generación de CSVs sucios
    FASE 2 → Limpieza y normalización con Pandas (1NF, 2NF, 3NF)
    FASE 3 → Migración a SQLite
    FASE 4 → Arquitectura SQL y operaciones CRUD

Universidad de La Sabana - Programación y Decisiones 2026-1
Parcial Corte 2 - Cafetería U. Sabana - Fase de Analítica
"""

from generar_datos import generar_csvs_sucios
from limpieza import LimpiadorProductos, LimpiadorClientes, LimpiadorProveedores
from base_datos import GestorBaseDatos


# ── Rutas de archivos ─────────────────────────────────────────────────────────

# CSVs sucios (generados al inicio)
CSV_PRODUCTOS_SUCIO    = "parcial_2_productos_sucios.csv"
CSV_CLIENTES_SUCIO     = "parcial_2_clientes_sucios.csv"
CSV_PROVEEDORES_SUCIO  = "parcial_2_proveedores_sucios.csv"

# CSVs limpios (exportados por Pandas)
CSV_PRODUCTOS_LIMPIO   = "parcial_2_productos_limpios.csv"
CSV_CLIENTES_LIMPIO    = "parcial_2_clientes_limpios.csv"
CSV_PROVEEDORES_LIMPIO = "parcial_2_proveedores_limpios.csv"

# Base de datos SQLite
RUTA_DB = "parcial_2_cafeteria.db"


def separador(titulo: str) -> None:
    """Imprime un separador visual con el título de la fase."""
    linea = "─" * 60
    print(f"\n{linea}")
    print(f"  {titulo}")
    print(linea)


def main() -> None:

    # ══════════════════════════════════════════════════════════════════════════
    # FASE 1: Generación de CSVs sucios
    # ══════════════════════════════════════════════════════════════════════════
    separador("FASE 1 — Generación de archivos CSV sucios")
    generar_csvs_sucios(".")

    # ══════════════════════════════════════════════════════════════════════════
    # FASE 2: Limpieza y Normalización con Pandas
    # ══════════════════════════════════════════════════════════════════════════
    separador("FASE 2 — Limpieza y Normalización (Pandas + 1NF/2NF/3NF)")

    # Productos
    print("\n[Productos]")
    limpiador_productos = (
        LimpiadorProductos(CSV_PRODUCTOS_SUCIO)
        .cargar()
        .limpiar()
    )
    limpiador_productos.exportar(CSV_PRODUCTOS_LIMPIO)
    df_productos = limpiador_productos.dataframe
    print(df_productos.to_string(index=False))

    # Clientes
    print("\n[Clientes]")
    limpiador_clientes = (
        LimpiadorClientes(CSV_CLIENTES_SUCIO)
        .cargar()
        .limpiar()
    )
    limpiador_clientes.exportar(CSV_CLIENTES_LIMPIO)
    df_clientes = limpiador_clientes.dataframe
    print(df_clientes.to_string(index=False))

    # Proveedores
    print("\n[Proveedores]")
    limpiador_proveedores = (
        LimpiadorProveedores(CSV_PROVEEDORES_SUCIO)
        .cargar()
        .limpiar()
    )
    limpiador_proveedores.exportar(CSV_PROVEEDORES_LIMPIO)
    df_proveedores = limpiador_proveedores.dataframe
    print(df_proveedores.to_string(index=False))

    # ══════════════════════════════════════════════════════════════════════════
    # FASE 3: Migración a SQLite
    # ══════════════════════════════════════════════════════════════════════════
    separador("FASE 3 — Migración a SQLite")

    db = GestorBaseDatos(RUTA_DB)
    db.conectar()
    db.migrar_dataframe(df_productos,   "productos")
    db.migrar_dataframe(df_clientes,    "clientes")
    db.migrar_dataframe(df_proveedores, "proveedores")
    db.listar_tablas()

    # ══════════════════════════════════════════════════════════════════════════
    # FASE 4: Arquitectura SQL y CRUD
    # ══════════════════════════════════════════════════════════════════════════
    separador("FASE 4 — Arquitectura SQL y CRUD")

    # Crear tabla ventas con PK / FK
    db.crear_tabla_ventas()

    # CREATE: Insertar 5 ventas
    print("\n--- CREATE (INSERT) ---")
    db.insertar_ventas()

    # READ: SELECT con INNER JOIN
    print("\n--- READ (SELECT + JOIN) ---")
    db.leer_ventas_con_join()

    # UPDATE: Modificar venta id_venta = 1
    print("\n--- UPDATE ---")
    db.actualizar_venta(id_venta=1, nueva_cantidad=5, nuevo_total=25000.0)

    # DELETE: Eliminar venta id_venta = 3
    print("\n--- DELETE ---")
    db.eliminar_venta(id_venta=3)

    # Verificar integridad referencial final
    print("\n--- Verificación FK ---")
    db.verificar_fk()
    db.listar_tablas()

    # Mostrar resultado final del SELECT tras UPDATE y DELETE
    print("\n--- Estado final de ventas ---")
    db.leer_ventas_con_join()

    db.cerrar()

    separador("✅ Pipeline completado exitosamente")
    print("""
  Archivos generados:
    • parcial_2_productos_sucios.csv
    • parcial_2_clientes_sucios.csv
    • parcial_2_proveedores_sucios.csv
    • parcial_2_productos_limpios.csv
    • parcial_2_clientes_limpios.csv
    • parcial_2_proveedores_limpios.csv
    • parcial_2_cafeteria.db  (tablas: clientes, productos, proveedores, ventas)
    """)


if __name__ == "__main__":
    main()
