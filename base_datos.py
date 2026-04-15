"""
base_datos.py
=============
Módulo de migración a SQLite y operaciones CRUD.
Universidad de La Sabana - Programación y Decisiones 2026-1
"""

import sqlite3
import pandas as pd
from datetime import date


class GestorBaseDatos:
    """
    Gestiona la conexión a SQLite, la migración de DataFrames y el CRUD
    de la tabla 'ventas'.

    Atributos
    ---------
    ruta_db : str
        Ruta del archivo .db de SQLite.
    conn : sqlite3.Connection | None
        Conexión activa a la base de datos.
    """

    def __init__(self, ruta_db: str) -> None:
        self.ruta_db = ruta_db
        self.conn: sqlite3.Connection | None = None

    # ── Conexión ──────────────────────────────────────────────────────────────

    def conectar(self) -> "GestorBaseDatos":
        """Abre la conexión a la base de datos SQLite."""
        self.conn = sqlite3.connect(self.ruta_db)
        # Habilitar llaves foráneas
        self.conn.execute("PRAGMA foreign_keys = ON;")
        print(f"  🔌 Conectado a: {self.ruta_db}")
        return self

    def cerrar(self) -> None:
        """Cierra la conexión a la base de datos."""
        if self.conn:
            self.conn.close()
            print("  🔒 Conexión cerrada.")

    # ── Migración desde DataFrames ────────────────────────────────────────────

    # Esquemas SQL explícitos con PK para que las FK de 'ventas' funcionen
    _ESQUEMAS: dict[str, str] = {
        "productos": """
            CREATE TABLE IF NOT EXISTS productos (
                id_producto       INTEGER PRIMARY KEY,
                nombre_producto   TEXT    NOT NULL,
                categoria         TEXT,
                precio            REAL,
                stock             INTEGER,
                fecha_vencimiento TEXT
            );
        """,
        "clientes": """
            CREATE TABLE IF NOT EXISTS clientes (
                id_cliente       INTEGER PRIMARY KEY,
                nombre_cliente   TEXT    NOT NULL,
                tipo_cliente     TEXT,
                email            TEXT,
                telefono         TEXT,
                fecha_nacimiento TEXT
            );
        """,
        "proveedores": """
            CREATE TABLE IF NOT EXISTS proveedores (
                nit_proveedor  INTEGER PRIMARY KEY,
                nombre_empresa TEXT    NOT NULL,
                ciudad         TEXT,
                contacto       TEXT,
                telefono       TEXT,
                email          TEXT
            );
        """,
    }

    def migrar_dataframe(
        self,
        df: pd.DataFrame,
        nombre_tabla: str,
    ) -> "GestorBaseDatos":
        """
        Crea la tabla con esquema explícito (PK incluida) y carga el DataFrame.

        Primero elimina la tabla si ya existe, la recrea con su esquema
        correcto (PRIMARY KEY declarada) y luego inserta los datos con
        pandas.to_sql(if_exists='append') para no sobrescribir el esquema.

        Parámetros
        ----------
        df : pd.DataFrame
            DataFrame limpio a migrar.
        nombre_tabla : str
            Nombre de la tabla destino ('productos', 'clientes' o 'proveedores').
        """
        # Eliminar tabla anterior si existe
        self.conn.execute(f"DROP TABLE IF EXISTS {nombre_tabla};")
        self.conn.commit()

        # Crear tabla con esquema explícito que declara la PK
        if nombre_tabla in self._ESQUEMAS:
            self.conn.execute(self._ESQUEMAS[nombre_tabla])
            self.conn.commit()

        # Insertar datos sin dejar que pandas redefina el esquema
        df.to_sql(nombre_tabla, self.conn, if_exists="append", index=False)
        print(f"  📤 Tabla '{nombre_tabla}' migrada ({len(df)} registros).")
        return self

    # ── Creación de tabla ventas con PK / FK ──────────────────────────────────

    def crear_tabla_ventas(self) -> "GestorBaseDatos":
        """Crea la tabla 'ventas' con llaves primaria y foráneas."""
        sql = """
        CREATE TABLE IF NOT EXISTS ventas (
            id_venta       INTEGER PRIMARY KEY AUTOINCREMENT,
            id_cliente     INTEGER NOT NULL,
            id_producto    INTEGER NOT NULL,
            nit_proveedor  INTEGER NOT NULL,
            cantidad       INTEGER NOT NULL,
            total_venta    REAL    NOT NULL,
            fecha_venta    TEXT    NOT NULL,
            FOREIGN KEY (id_cliente)    REFERENCES clientes(id_cliente),
            FOREIGN KEY (id_producto)   REFERENCES productos(id_producto),
            FOREIGN KEY (nit_proveedor) REFERENCES proveedores(nit_proveedor)
        );
        """
        self.conn.execute(sql)
        self.conn.commit()
        print("  🏗️  Tabla 'ventas' creada con PK y FK.")
        return self

    # ── CRUD ──────────────────────────────────────────────────────────────────

    def insertar_ventas(self) -> "GestorBaseDatos":
        """
        CREATE – Inserta 5 ventas de ejemplo respetando las FK existentes.
        Los id_cliente, id_producto y nit_proveedor deben existir en sus
        respectivas tablas para que PRAGMA foreign_keys = ON los acepte.
        """
        hoy = date.today().strftime("%Y-%m-%d")

        ventas = [
            (101, 1,  900111, 2,  10000.0, hoy),
            (102, 3,  600444, 1,   3000.0, hoy),
            (103, 5,  500555, 3,   4500.0, hoy),
            (104, 19, 200888, 1,   1500.0, hoy),
            (105, 9,  700333, 2,   6000.0, hoy),
        ]

        sql = """
        INSERT INTO ventas
            (id_cliente, id_producto, nit_proveedor, cantidad, total_venta, fecha_venta)
        VALUES (?, ?, ?, ?, ?, ?);
        """
        self.conn.executemany(sql, ventas)
        self.conn.commit()
        print("  ➕ INSERT: 5 ventas insertadas.")
        return self

    def leer_ventas_con_join(self) -> pd.DataFrame:
        """
        READ – SELECT con INNER JOIN mostrando nombre del cliente,
        nombre del producto y total de la venta.
        """
        sql = """
        SELECT
            c.nombre_cliente  AS cliente,
            p.nombre_producto AS producto,
            v.cantidad,
            v.total_venta,
            v.fecha_venta
        FROM ventas v
        INNER JOIN clientes   c ON v.id_cliente   = c.id_cliente
        INNER JOIN productos  p ON v.id_producto  = p.id_producto
        ORDER BY v.id_venta;
        """
        df = pd.read_sql_query(sql, self.conn)
        print("  🔍 SELECT con JOIN ejecutado:")
        print(df.to_string(index=False))
        return df

    def actualizar_venta(self, id_venta: int, nueva_cantidad: int, nuevo_total: float) -> "GestorBaseDatos":
        """
        UPDATE – Actualiza la cantidad y total_venta de una venta específica.
        """
        sql = """
        UPDATE ventas
        SET cantidad = ?, total_venta = ?
        WHERE id_venta = ?;
        """
        self.conn.execute(sql, (nueva_cantidad, nuevo_total, id_venta))
        self.conn.commit()
        filas = self.conn.execute(
            "SELECT changes();"
        ).fetchone()[0]
        print(f"  ✏️  UPDATE: id_venta={id_venta} → cantidad={nueva_cantidad}, total_venta={nuevo_total} ({filas} fila(s) afectada(s)).")
        return self

    def eliminar_venta(self, id_venta: int) -> "GestorBaseDatos":
        """
        DELETE – Elimina una venta por su id_venta.
        """
        self.conn.execute("DELETE FROM ventas WHERE id_venta = ?;", (id_venta,))
        self.conn.commit()
        print(f"  🗑️  DELETE: Venta id_venta={id_venta} eliminada.")
        return self

    # ── Utilidades ────────────────────────────────────────────────────────────

    def listar_tablas(self) -> list[str]:
        """Retorna los nombres de todas las tablas en la base de datos."""
        cur = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
        )
        tablas = [row[0] for row in cur.fetchall()]
        print(f"  📋 Tablas en la BD: {tablas}")
        return tablas

    def verificar_fk(self) -> "GestorBaseDatos":
        """Verifica la integridad referencial de todas las tablas."""
        resultado = self.conn.execute("PRAGMA foreign_key_check;").fetchall()
        if resultado:
            print(f"  ⚠️  Problemas de FK detectados: {resultado}")
        else:
            print("  ✅ Integridad referencial OK: sin violaciones de FK.")
        return self
