"""
limpieza.py
===========
Módulo de limpieza y normalización de DataFrames (Pandas).
Aplica las formas normales 1NF, 2NF y 3NF.
Universidad de La Sabana - Programación y Decisiones 2026-1
"""

import pandas as pd
from datetime import date


class LimpiadorProductos:
    """
    Encapsula la limpieza y normalización del DataFrame de Productos.

    1NF : Columna 'producto_categoria' contiene dos valores → se separa en
          'nombre_producto' y 'categoria'.
    2NF : Todos los atributos dependen completamente de 'id_producto' (PK).
    3NF : No existen dependencias transitivas; se eliminan columnas derivadas
          si las hubiera.
    """

    def __init__(self, ruta_csv: str) -> None:
        self.ruta_csv = ruta_csv
        self.df: pd.DataFrame = pd.DataFrame()

    def cargar(self) -> "LimpiadorProductos":
        """Carga el CSV sucio en el DataFrame interno."""
        self.df = pd.read_csv(self.ruta_csv)
        print(f"  📥 Productos cargados: {len(self.df)} filas")
        return self

    def limpiar(self) -> "LimpiadorProductos":
        """Aplica todas las transformaciones de limpieza y normalización."""
        df = self.df.copy()

        # ── 1NF: Separar 'producto_categoria' en dos columnas atómicas ──────
        split = df["producto_categoria"].str.split(" - ", n=1, expand=True)
        df["nombre_producto"] = split[0].str.strip().str.title()
        df["categoria"] = split[1].str.strip().str.title()
        df.drop(columns=["producto_categoria"], inplace=True)

        # ── Limpiar precio: quitar '$' y convertir a float ───────────────────
        df["precio"] = (
            df["precio"]
            .astype(str)
            .str.replace("$", "", regex=False)
            .str.strip()
            .astype(float)
        )

        # ── Manejo de nulos en stock: 0 si no se registra ────────────────────
        df["stock"] = pd.to_numeric(df["stock"], errors="coerce").fillna(0).astype(int)

        # ── Fecha de vencimiento: rellenar nulos con fecha de hoy ────────────
        df["fecha_vencimiento"] = pd.to_datetime(
            df["fecha_vencimiento"], errors="coerce"
        ).fillna(pd.Timestamp(date.today()))
        df["fecha_vencimiento"] = df["fecha_vencimiento"].dt.strftime("%Y-%m-%d")

        # ── Reordenar columnas para claridad ─────────────────────────────────
        df = df[
            ["id_producto", "nombre_producto", "categoria", "precio",
             "stock", "fecha_vencimiento"]
        ]

        self.df = df
        print("  🧹 Productos limpiados y normalizados.")
        return self

    def exportar(self, ruta_destino: str) -> "LimpiadorProductos":
        """Guarda el DataFrame limpio en un CSV."""
        self.df.to_csv(ruta_destino, index=False, encoding="utf-8")
        print(f"  💾 Exportado: {ruta_destino}")
        return self

    @property
    def dataframe(self) -> pd.DataFrame:
        return self.df


class LimpiadorClientes:
    """
    Encapsula la limpieza y normalización del DataFrame de Clientes.

    1NF : Columna 'cliente_tipo' contiene nombre y tipo → se separa en
          'nombre_cliente' y 'tipo_cliente'.
    2NF : Todos los atributos dependen de 'id_cliente' (PK).
    3NF : La columna 'edad' es derivada de 'fecha_nacimiento' → se elimina
          para evitar dependencia transitiva.
    """

    def __init__(self, ruta_csv: str) -> None:
        self.ruta_csv = ruta_csv
        self.df: pd.DataFrame = pd.DataFrame()

    def cargar(self) -> "LimpiadorClientes":
        self.df = pd.read_csv(self.ruta_csv)
        print(f"  📥 Clientes cargados: {len(self.df)} filas")
        return self

    def limpiar(self) -> "LimpiadorClientes":
        df = self.df.copy()

        # ── 1NF: Separar 'cliente_tipo' en dos columnas atómicas ─────────────
        split = df["cliente_tipo"].str.split(" - ", n=1, expand=True)
        df["nombre_cliente"] = split[0].str.strip().str.title()
        df["tipo_cliente"] = split[1].str.strip().str.title()
        df.drop(columns=["cliente_tipo"], inplace=True)

        # ── 3NF: Eliminar 'edad' (dato derivado de fecha_nacimiento) ─────────
        df.drop(columns=["edad"], inplace=True)

        # ── Nulos en email y teléfono ─────────────────────────────────────────
        df["email"] = df["email"].fillna("No Registra")
        df["telefono"] = (
            df["telefono"]
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
            .replace("nan", "No Registra")
        )

        # ── Fecha de nacimiento: convertir y rellenar nulos ───────────────────
        df["fecha_nacimiento"] = pd.to_datetime(
            df["fecha_nacimiento"], errors="coerce"
        ).fillna(pd.Timestamp(date.today()))
        df["fecha_nacimiento"] = df["fecha_nacimiento"].dt.strftime("%Y-%m-%d")

        # ── Reordenar columnas ────────────────────────────────────────────────
        df = df[
            ["id_cliente", "nombre_cliente", "tipo_cliente",
             "email", "telefono", "fecha_nacimiento"]
        ]

        self.df = df
        print("  🧹 Clientes limpiados y normalizados.")
        return self

    def exportar(self, ruta_destino: str) -> "LimpiadorClientes":
        self.df.to_csv(ruta_destino, index=False, encoding="utf-8")
        print(f"  💾 Exportado: {ruta_destino}")
        return self

    @property
    def dataframe(self) -> pd.DataFrame:
        return self.df


class LimpiadorProveedores:
    """
    Encapsula la limpieza y normalización del DataFrame de Proveedores.

    1NF : Columna 'empresa_ciudad' contiene nombre y ciudad → se separa en
          'nombre_empresa' y 'ciudad'.
    2NF : Todos los atributos dependen de 'nit_proveedor' (PK).
    3NF : Sin dependencias transitivas adicionales.
    """

    def __init__(self, ruta_csv: str) -> None:
        self.ruta_csv = ruta_csv
        self.df: pd.DataFrame = pd.DataFrame()

    def cargar(self) -> "LimpiadorProveedores":
        self.df = pd.read_csv(self.ruta_csv)
        print(f"  📥 Proveedores cargados: {len(self.df)} filas")
        return self

    def limpiar(self) -> "LimpiadorProveedores":
        df = self.df.copy()

        # ── 1NF: Separar 'empresa_ciudad' en dos columnas atómicas ───────────
        split = df["empresa_ciudad"].str.split(" - ", n=1, expand=True)
        df["nombre_empresa"] = split[0].str.strip().str.title()
        df["ciudad"] = split[1].str.strip().str.title()
        df.drop(columns=["empresa_ciudad"], inplace=True)

        # ── Nulos en contacto ─────────────────────────────────────────────────
        df["contacto"] = df["contacto"].replace("NaN", "No Registra").fillna("No Registra")

        # ── Nulos en teléfono ─────────────────────────────────────────────────
        df["telefono"] = (
            df["telefono"]
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
            .replace("nan", "No Registra")
            .fillna("No Registra")
        )

        # ── Nulos en email ────────────────────────────────────────────────────
        df["email"] = df["email"].fillna("No Registra").replace("", "No Registra")

        # ── Reordenar columnas ────────────────────────────────────────────────
        df = df[
            ["nit_proveedor", "nombre_empresa", "ciudad",
             "contacto", "telefono", "email"]
        ]

        self.df = df
        print("  🧹 Proveedores limpiados y normalizados.")
        return self

    def exportar(self, ruta_destino: str) -> "LimpiadorProveedores":
        self.df.to_csv(ruta_destino, index=False, encoding="utf-8")
        print(f"  💾 Exportado: {ruta_destino}")
        return self

    @property
    def dataframe(self) -> pd.DataFrame:
        return self.df
