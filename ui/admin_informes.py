import customtkinter as ctk
import pandas as pd
from tkinter import messagebox, filedialog
import os
import webbrowser

class AdminInformes(ctk.CTkFrame):
    def __init__(self, master, db):
        super().__init__(master)
        self.db = db
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Container
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.grid(row=0, column=0, padx=50, pady=50)
        
        self.lbl_title = ctk.CTkLabel(container, text="Generación de Exportables HTML (Estilizados)", font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_title.pack(pady=(20, 30))
        
        # Opciones
        self.btn_inv = ctk.CTkButton(container, text="📦 Inventario Global", height=50, font=ctk.CTkFont(weight="bold", size=16), command=self.exportar_inventario)
        self.btn_inv.pack(pady=10, padx=50, fill="x")
        
        self.btn_stock = ctk.CTkButton(container, text="⚠️ Productos con Stock Crítico (<5)", height=50, fg_color="#e67e22", hover_color="#d35400", font=ctk.CTkFont(weight="bold", size=16), command=self.exportar_bajo_stock)
        self.btn_stock.pack(pady=10, padx=50, fill="x")
        
        self.btn_ventas = ctk.CTkButton(container, text="🧾 Historial de Ventas Detallado", height=50, fg_color="#27ae60", hover_color="#2ecc71", font=ctk.CTkFont(weight="bold", size=16), command=self.modal_exportar_ventas)
        self.btn_ventas.pack(pady=10, padx=50, fill="x")
        
        self.btn_cajas = ctk.CTkButton(container, text="🏦 Turnos de Caja y Arqueos", height=50, fg_color="#8e44ad", hover_color="#9b59b6", font=ctk.CTkFont(weight="bold", size=16), command=self.exportar_arqueos)
        self.btn_cajas.pack(pady=10, padx=50, fill="x")

    def guardar_html_estilizado(self, df, titulo, archivo_defecto):
        path = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML Document", "*.html")], initialfile=archivo_defecto)
        if not path: return
        
        html_table = df.to_html(index=False, classes="styled-table", escape=False)
        
        html_template = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{titulo}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background-color: #f4f7f6;
                    color: #333;
                    margin: 0;
                    padding: 40px;
                }}
                .report-container {{
                    max-width: 1200px;
                    margin: auto;
                    background: white;
                    padding: 30px;
                    border-radius: 12px;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                }}
                h1 {{
                    color: #2c3e50;
                    text-align: center;
                    border-bottom: 2px solid #3498db;
                    padding-bottom: 15px;
                    margin-bottom: 30px;
                }}
                table.styled-table {{
                    width: 100%;
                    border-collapse: collapse;
                    font-size: 0.95em;
                    min-width: 400px;
                    box-shadow: 0 0 20px rgba(0, 0, 0, 0.05);
                    border-radius: 8px 8px 0 0;
                    overflow: hidden;
                }}
                table.styled-table thead tr {{
                    background-color: #3498db;
                    color: #ffffff;
                    text-align: left;
                }}
                table.styled-table th,
                table.styled-table td {{
                    padding: 15px 20px;
                }}
                table.styled-table tbody tr {{
                    border-bottom: 1px solid #dddddd;
                }}
                table.styled-table tbody tr:nth-of-type(even) {{
                    background-color: #f9fbfd;
                }}
                table.styled-table tbody tr:last-of-type {{
                    border-bottom: 2px solid #3498db;
                }}
                table.styled-table tbody tr.active-row {{
                    font-weight: bold;
                    color: #3498db;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 30px;
                    font-size: 0.8em;
                    color: #7f8c8d;
                }}
                .print-btn {{
                    display: block;
                    width: 200px;
                    margin: 20px auto;
                    padding: 10px;
                    text-align: center;
                    background-color: #2ecc71;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                }}
                @media print {{
                    .print-btn {{ display: none; }}
                    body {{ background-color: white; padding: 0; }}
                    .report-container {{ box-shadow: none; }}
                }}
            </style>
        </head>
        <body>
            <div class="report-container">
                <h1>{titulo}</h1>
                <button class="print-btn" onclick="window.print()">🖨️ Imprimir / Guardar PDF</button>
                {html_table}
                <div class="footer">Generado automáticamente por POS System - {pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")}</div>
            </div>
        </body>
        </html>
        """
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(html_template)
            
            messagebox.showinfo("Éxito", "Informe exportado correctamente.")
            # Auto-abrir en el navegador
            webbrowser.open(f"file://{os.path.abspath(path)}")
        except Exception as e:
            messagebox.showerror("Error", f"Fallo al guardar archivo: {e}")

    def exportar_inventario(self):
        query = """
            SELECT p.codigo_barras, p.nombre, c.nombre as categoria, 
                   p.stock, p.precio_compra, p.precio_venta 
            FROM productos p 
            LEFT JOIN categorias c ON p.id_categoria = c.id
        """
        data = self.db.fetch_all(query)
        if not data: return messagebox.showinfo("Aviso", "No hay datos.")
            
        df = pd.DataFrame(data, columns=["Cód. Barras", "Producto", "Categoría", "Stock", "Precio Compra", "Precio Venta"])
        df['Precio Compra'] = df['Precio Compra'].apply(lambda x: f"${x:,.2f}")
        df['Precio Venta'] = df['Precio Venta'].apply(lambda x: f"${x:,.2f}")
        self.guardar_html_estilizado(df, "Reporte de Inventario Global", "Reporte_Inventario.html")

    def exportar_bajo_stock(self):
        query = """
            SELECT p.codigo_barras, p.nombre, c.nombre as categoria, p.stock
            FROM productos p LEFT JOIN categorias c ON p.id_categoria = c.id
            WHERE p.stock < 5
        """
        data = self.db.fetch_all(query)
        if not data: return messagebox.showinfo("Aviso", "No hay productos en estado crítico.")
            
        df = pd.DataFrame(data, columns=["Cód. Barras", "Producto", "Categoría", "Stock Actual"])
        self.guardar_html_estilizado(df, "Productos con Stock Crítico", "Reporte_Alertas_Stock.html")

    def modal_exportar_ventas(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Filtro de Fechas - Ventas")
        modal.geometry("350x300")
        modal.grab_set()
        
        ctk.CTkLabel(modal, text="Rango de Fechas", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(20, 10))
        
        hoy_str = pd.Timestamp.now().strftime("%Y-%m-%d")
        mes_inicio_str = pd.Timestamp.now().replace(day=1).strftime("%Y-%m-%d")
        
        ctk.CTkLabel(modal, text="Desde (YYYY-MM-DD):").pack(pady=(10, 0))
        ent_desde = ctk.CTkEntry(modal, width=200, justify="center")
        ent_desde.pack(pady=5)
        ent_desde.insert(0, mes_inicio_str)
        
        ctk.CTkLabel(modal, text="Hasta (YYYY-MM-DD):").pack(pady=(10, 0))
        ent_hasta = ctk.CTkEntry(modal, width=200, justify="center")
        ent_hasta.pack(pady=5)
        ent_hasta.insert(0, hoy_str)
        
        def generar():
            d = ent_desde.get().strip() + " 00:00:00"
            h = ent_hasta.get().strip() + " 23:59:59"
            modal.destroy()
            self.procesar_exportar_ventas(d, h)
            
        ctk.CTkButton(modal, text="Exportar a HTML", fg_color="#27ae60", command=generar).pack(pady=20)
        
    def procesar_exportar_ventas(self, fecha_desde, fecha_hasta):
        query = """
            SELECT v.fecha, u.usuario as cajero, p.nombre as producto, 
                   dv.cantidad, dv.precio_unitario, dv.subtotal
            FROM ventas v
            JOIN usuarios u ON v.id_usuario = u.id
            JOIN detalle_ventas dv ON v.id = dv.id_venta
            JOIN productos p ON dv.id_producto = p.id
            WHERE v.fecha >= ? AND v.fecha <= ?
            ORDER BY v.fecha DESC
        """
        data = self.db.fetch_all(query, (fecha_desde, fecha_hasta))
        if not data: return messagebox.showinfo("Aviso", "No hay ventas en este rango de fechas.")
            
        df = pd.DataFrame(data, columns=["Fecha Transacción", "Cajero", "Producto Vendido", "Cant.", "Precio Un.", "Subtotal"])
        df['Precio Un.'] = df['Precio Un.'].apply(lambda x: f"${x:,.2f}")
        df['Subtotal'] = df['Subtotal'].apply(lambda x: f"${x:,.2f}")
        
        fecha_titulo = fecha_desde[:10] if fecha_desde[:10] == fecha_hasta[:10] else f"del {fecha_desde[:10]} al {fecha_hasta[:10]}"
        self.guardar_html_estilizado(df, f"Historial Detallado de Ventas ({fecha_titulo})", "Reporte_Ventas_Filtrado.html")

    def exportar_arqueos(self):
        query = """
            SELECT c.id, u.usuario, c.fecha_apertura, c.fecha_cierre, c.monto_inicial, c.monto_final, c.estado
            FROM caja c LEFT JOIN usuarios u ON c.id_usuario = u.id
            ORDER BY c.id DESC
        """
        data = self.db.fetch_all(query)
        if not data: return messagebox.showinfo("Aviso", "No hay registros de cajas.")
            
        df = pd.DataFrame(data, columns=["ID Turno", "Cajero/Responsable", "Apertura", "Cierre", "Base Inicial", "Monto Final (Arqueo)", "Estado"])
        df['Base Inicial'] = df['Base Inicial'].apply(lambda x: f"${x:,.2f}" if pd.notnull(x) else "-")
        df['Monto Final (Arqueo)'] = df['Monto Final (Arqueo)'].apply(lambda x: f"${x:,.2f}" if pd.notnull(x) else "-")
        self.guardar_html_estilizado(df, "Historial de Cierres de Caja (Arqueos)", "Reporte_Cajas.html")
