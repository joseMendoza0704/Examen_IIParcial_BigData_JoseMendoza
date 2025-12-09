import pandas as pd


def main():
    ventas = pd.read_csv("ventas.csv")
    clientes = pd.read_csv("Clientes.csv")

    # Armonizar nombre de precio unitario
    if "Precio_Unitario" in ventas.columns:
        precio_col = "Precio_Unitario"
    elif "PrecioUnitario" in ventas.columns:
        ventas = ventas.rename(columns={"PrecioUnitario": "Precio_Unitario"})
        precio_col = "Precio_Unitario"
    else:
        raise ValueError("No se encontró columna de precio unitario en ventas.csv")

    # Conversión numérica
    ventas["Cantidad"] = pd.to_numeric(ventas["Cantidad"], errors="coerce")
    ventas[precio_col] = pd.to_numeric(ventas[precio_col], errors="coerce")
    ventas["Total"] = pd.to_numeric(ventas["Total"], errors="coerce")

    # Normalizar textos para merge
    ventas["Cliente"] = ventas["Cliente"].astype(str).str.strip()
    clientes["Cliente"] = clientes["Cliente"].astype(str).str.strip()

    cols_clientes_min = [
        c for c in ["Cliente", "Ciudad", "Categoria_Cliente"] if c in clientes.columns
    ]
    ventas_cli = ventas.merge(
        clientes[cols_clientes_min],
        on="Cliente",
        how="left"
    )

    # Agrupación multinivel
    group_cols = ["Cliente", "Producto", "Ciudad", "Categoria_Cliente"]
    group_cols = [c for c in group_cols if c in ventas_cli.columns]

    reporte = (
        ventas_cli
        .groupby(group_cols)
        .agg(
            Suma_Total=("Total", "sum"),
            Promedio_Precio_Unitario=(precio_col, "mean"),
            Cantidad_Compras=("Total", "count"),
        )
        .reset_index()
    )

    # Ordenar por Ciudad asc y Total desc
    if "Ciudad" in reporte.columns:
        reporte = reporte.sort_values(
            by=["Ciudad", "Suma_Total"],
            ascending=[True, False],
        )
    else:
        reporte = reporte.sort_values(by="Suma_Total", ascending=False)

    # Exportar
    reporte.to_csv("reporte_multinivel.csv", index=False)

    # Ciudad con mayor volumen total (manejar caso sin datos)
    if "Ciudad" in ventas_cli.columns:
        ciudad_volumen = (
            ventas_cli.groupby("Ciudad")["Total"]
            .sum()
            .sort_values(ascending=False)
        )
        if len(ciudad_volumen) > 0:
            ciudad_top = ciudad_volumen.index[0]
        else:
            ciudad_top = "No disponible (no hubo coincidencia Cliente-Ciudad)"
    else:
        ciudad_top = "No disponible (columna Ciudad no existe)"

    # Cliente con mayor variedad de productos
    if {"Cliente", "Producto"}.issubset(ventas_cli.columns):
        variedad = (
            ventas_cli.groupby("Cliente")["Producto"]
            .nunique()
            .sort_values(ascending=False)
        )
        if len(variedad) > 0:
            cliente_top = variedad.index[0]
        else:
            cliente_top = "No disponible"
    else:
        cliente_top = "No disponible"

    print(f"Ciudad con mayor volumen total: {ciudad_top}")
    print(f"Cliente con mayor variedad de productos: {cliente_top}")


if __name__ == "__main__":
    main()
