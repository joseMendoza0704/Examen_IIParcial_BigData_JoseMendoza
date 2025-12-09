import pandas as pd
import numpy as np
from collections import defaultdict


def calcular_impuesto(total_serie):
    condiciones = [
        total_serie < 5000,
        (total_serie >= 5000) & (total_serie <= 20000),
        total_serie > 20000,
    ]
    tasas = [0.10, 0.15, 0.18]
    return np.select(condiciones, tasas, default=0) * total_serie


def main():
    chunk_size = 1000
    total_final_global = 0.0
    ventas_por_producto = defaultdict(float)
    mejor_chunk_num = None
    mejor_chunk_total = 0.0

    chunk_iter = pd.read_csv("ventas.csv", chunksize=chunk_size)

    for i, chunk in enumerate(chunk_iter, start=1):
        # Armonizar nombre de precio unitario
        if "Precio_Unitario" in chunk.columns:
            precio_col = "Precio_Unitario"
        elif "PrecioUnitario" in chunk.columns:
            chunk = chunk.rename(columns={"PrecioUnitario": "Precio_Unitario"})
            precio_col = "Precio_Unitario"
        else:
            raise ValueError("No se encontró columna de precio unitario en ventas.csv")

        # Conversión numérica
        chunk["Cantidad"] = pd.to_numeric(chunk["Cantidad"], errors="coerce")
        chunk[precio_col] = pd.to_numeric(chunk[precio_col], errors="coerce")
        chunk["Total"] = pd.to_numeric(chunk["Total"], errors="coerce")

        # Subtotal
        chunk["Subtotal"] = chunk["Cantidad"] * chunk[precio_col]

        # Impuesto según Total
        chunk["Impuesto"] = calcular_impuesto(chunk["Total"])

        # Total final (Total + Impuesto)
        chunk["Total_Final"] = chunk["Total"] + chunk["Impuesto"]

        # Acumular total global
        total_chunk = chunk["Total_Final"].sum(skipna=True)
        total_final_global += total_chunk

        # Acumular ventas por producto
        if "Producto" in chunk.columns:
            ventas_prod = (
                chunk.groupby("Producto")["Total_Final"].sum(min_count=1)
            )
            for prod, valor in ventas_prod.items():
                ventas_por_producto[prod] += float(valor)

        # Determinar chunk con mayor contribución
        if total_chunk > mejor_chunk_total:
            mejor_chunk_total = total_chunk
            mejor_chunk_num = i

    # Top 5 productos
    top_productos = sorted(
        ventas_por_producto.items(),
        key=lambda x: x[1],
        reverse=True,
    )[:5]

    print(f"Total Final Global: {total_final_global:.2f}")
    print("Top 5 productos más vendidos (por Total_Final):")
    for prod, valor in top_productos:
        print(f"  {prod}: {valor:.2f}")

    if mejor_chunk_num is not None:
        print(
            f"Chunk con mayor contribución en ventas: #{mejor_chunk_num} "
            f"con Total_Final = {mejor_chunk_total:.2f}"
        )
    else:
        print("No se procesaron chunks.")


if __name__ == "__main__":
    main()
