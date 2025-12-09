import pandas as pd
import numpy as np


def main():
    ventas = pd.read_csv("ventas.csv")

    # Armonizar nombre de columna de precio unitario
    if "Precio_Unitario" in ventas.columns:
        precio_col = "Precio_Unitario"
    elif "PrecioUnitario" in ventas.columns:
        ventas = ventas.rename(columns={"PrecioUnitario": "Precio_Unitario"})
        precio_col = "Precio_Unitario"
    else:
        raise ValueError("No se encontró columna de precio unitario en ventas.csv")

    # Conversión a numérico
    ventas["Cantidad"] = pd.to_numeric(ventas["Cantidad"], errors="coerce")
    ventas[precio_col] = pd.to_numeric(ventas[precio_col], errors="coerce")
    ventas["Total"] = pd.to_numeric(ventas["Total"], errors="coerce")

    # Subtotal
    ventas["Subtotal"] = ventas["Cantidad"] * ventas[precio_col]

    # Error relativo (respecto a Total)
    # Evitar división por cero
    diff = (ventas["Subtotal"] - ventas["Total"]).abs()
    ventas["Error_Relativo"] = np.where(
        ventas["Total"] != 0,
        diff / ventas["Total"].abs(),
        np.nan,
    )

    # Inconsistencias: diferencia > 5 %
    inconsistentes = ventas[ventas["Error_Relativo"] > 0.05].copy()

    # Exportar inconsistencias
    inconsistentes.to_csv("inconsistencias.csv", index=False)

    # Métricas
    total_inconsistentes = len(inconsistentes)
    promedio_error = inconsistentes["Error_Relativo"].mean(skipna=True)

    if total_inconsistentes > 0 and "Producto" in inconsistentes.columns:
        producto_mas_inconsistente = (
            inconsistentes["Producto"].value_counts().idxmax()
        )
    else:
        producto_mas_inconsistente = "No disponible"

    print(f"Total de registros inconsistentes: {total_inconsistentes}")
    print(f"Promedio del error relativo: {promedio_error:.4f}")
    print(f"Producto con más inconsistencias: {producto_mas_inconsistente}")


if __name__ == "__main__":
    main()
