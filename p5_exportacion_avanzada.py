import os
import re
import unicodedata
import pandas as pd


def clean_name(text):
    """
    Limpia nombres para usarlos en carpetas/archivos:
    - Elimina tildes y caracteres no ASCII.
    - Quita comillas.
    - Reemplaza caracteres no válidos por '_'.
    """
    text = str(text).strip()
    # Normalizar unicode y eliminar acentos
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")

    # Quitar comillas
    text = text.replace('"', "").replace("'", "").replace("`", "")

    # Reemplazar cualquier cosa que no sea letra, número, = o _ por _
    text = re.sub(r"[^A-Za-z0-9_=]+", "_", text)

    # Evitar múltiples guiones bajos
    text = re.sub(r"_+", "_", text).strip("_")

    return text or "desconocido"


def main():
    ventas = pd.read_csv("ventas.csv")

    # Armonizar nombre de precio unitario
    if "Precio_Unitario" in ventas.columns:
        precio_col = "Precio_Unitario"
    elif "PrecioUnitario" in ventas.columns:
        ventas = ventas.rename(columns={"PrecioUnitario": "Precio_Unitario"})
        precio_col = "Precio_Unitario"
    else:
        raise ValueError("No se encontró columna de precio unitario en ventas.csv")

    # Conversión numérica
    ventas["Total"] = pd.to_numeric(ventas["Total"], errors="coerce")
    ventas[precio_col] = pd.to_numeric(ventas[precio_col], errors="coerce")

    # Carpeta raíz de salida
    root_dir = "salidas"
    os.makedirs(root_dir, exist_ok=True)

    # Exportación segmentada por producto
    if "Producto" not in ventas.columns:
        raise ValueError("ventas.csv debe contener la columna 'Producto'")

    for producto, df_prod in ventas.groupby("Producto"):
        prod_limpio = clean_name(producto)
        folder_name = f"Producto={prod_limpio}"
        folder_path = os.path.join(root_dir, folder_name)
        os.makedirs(folder_path, exist_ok=True)

        # CSV por producto
        csv_path = os.path.join(folder_path, "archivo.csv")
        df_prod.to_csv(csv_path, index=False)

        # Métricas por producto
        total_ventas = df_prod["Total"].sum(skipna=True)
        cantidad_reg = len(df_prod)
        precio_prom = df_prod[precio_col].mean(skipna=True)

        # resumen.txt
        resumen_path = os.path.join(folder_path, "resumen.txt")
        with open(resumen_path, "w", encoding="utf-8") as f:
            f.write(f"Producto: {producto}\n")
            f.write(f"Total de ventas del producto: {total_ventas:.2f}\n")
            f.write(f"Cantidad de registros: {cantidad_reg}\n")
            f.write(f"Precio Unitario promedio: {precio_prom:.2f}\n")

    # Resumen global por producto
    resumen_global = (
        ventas
        .groupby("Producto")
        .agg(
            Total_Ventas=("Total", "sum"),
            Cantidad_Registros=("Total", "count"),
            Precio_Unitario_Promedio=(precio_col, "mean"),
        )
        .reset_index()
    )

    resumen_global_path = os.path.join(root_dir, "resumen_global_productos.csv")
    resumen_global.to_csv(resumen_global_path, index=False)

    print(f"Exportación segmentada completada en la carpeta '{root_dir}'.")


if __name__ == "__main__":
    main()
