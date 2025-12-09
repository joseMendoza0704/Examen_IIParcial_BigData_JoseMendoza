import pandas as pd


def corregir_tipo_promedio(df, columnas_numericas):
    """
    Convierte columnas a numéricas y reemplaza valores inválidos (NaN)
    por el promedio de la columna.
    """
    for col in columnas_numericas:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        media = df[col].mean(skipna=True)
        df[col] = df[col].fillna(media)
    return df


def main():
    # Lectura de archivos
    ventas = pd.read_csv("ventas.csv")
    clientes = pd.read_csv("Clientes.csv")
    productos = pd.read_csv("productos.csv")

    # Armonizar nombre de columna de precio unitario
    if "Precio_Unitario" in ventas.columns:
        precio_col = "Precio_Unitario"
    elif "PrecioUnitario" in ventas.columns:
        ventas = ventas.rename(columns={"PrecioUnitario": "Precio_Unitario"})
        precio_col = "Precio_Unitario"
    else:
        raise ValueError("No se encontró columna de precio unitario en ventas.csv")

    # Asegurar columnas esperadas en clientes y productos
    # (solo se usan las relevantes)
    if not {"Cliente"}.issubset(clientes.columns):
        raise ValueError("Clientes.csv debe contener la columna 'Cliente'")
    if not {"Producto"}.issubset(productos.columns):
        raise ValueError("productos.csv debe contener la columna 'Producto'")

    filas_iniciales = len(ventas)

    # Normalizar texto para comparaciones
    ventas["Producto"] = ventas["Producto"].astype(str).str.strip()
    productos["Producto"] = productos["Producto"].astype(str).str.strip()

    # Filtrar por productos existentes
    productos_validos = productos["Producto"].unique()
    ventas_prod = ventas[ventas["Producto"].isin(productos_validos)]
    despues_productos = len(ventas_prod)

    # Normalizar cliente
    ventas_prod["Cliente"] = ventas_prod["Cliente"].astype(str).str.strip()
    clientes["Cliente"] = clientes["Cliente"].astype(str).str.strip()

    # Filtrar por clientes existentes
    clientes_validos = clientes["Cliente"].unique()
    ventas_filtradas = ventas_prod[ventas_prod["Cliente"].isin(clientes_validos)]
    despues_clientes = len(ventas_filtradas)

    rechazadas_por_producto = filas_iniciales - despues_productos
    rechazadas_por_cliente = despues_productos - despues_clientes
    rechazadas_totales = filas_iniciales - despues_clientes

    # Corregir tipos de datos numéricos
    columnas_numericas = ["Cantidad", precio_col, "Total"]
    ventas_corregidas = corregir_tipo_promedio(ventas_filtradas, columnas_numericas)

    # Integración con clientes (por Cliente)
    cols_clientes_min = [c for c in ["Cliente", "Ciudad", "Categoria_Cliente"] if c in clientes.columns]
    ventas_clientes = ventas_corregidas.merge(
        clientes[cols_clientes_min],
        on="Cliente",
        how="left"
    )

    # Integración con productos (por Producto)
    ventas_final = ventas_clientes.merge(
        productos,
        on="Producto",
        how="left",
        suffixes=("", "_producto")
    )

    # Reporte
    print(f"Filas rechazadas por producto: {rechazadas_por_producto}")
    print(f"Filas rechazadas por cliente: {rechazadas_por_cliente}")
    print(f"Total de filas rechazadas: {rechazadas_totales}")
    print(f"Filas finales en el DataFrame integrado: {len(ventas_final)}")
    print("\nPrimeras 10 filas del DataFrame final:")
    print(ventas_final.head(10))


if __name__ == "__main__":
    main()
