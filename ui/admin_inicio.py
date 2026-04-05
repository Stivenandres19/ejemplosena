import customtkinter as ctk
import datetime
from tkinter import ttk

class AdminInicio(ctk.CTkFrame):
    def __init__(self, master, db):
        super().__init__(master)
        self.db = db
        
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Título Elegante
        self.lbl_title = ctk.CTkLabel(self, text="📊 Dashboard e Inteligencia de Negocio", font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_title.grid(row=0, column=0, pady=(20, 20), sticky="n")
        
        # --- FILA SUPERIOR: Tarjetas KPI ---
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        card_kwargs = {
            "fg_color": ("gray90", "#1C1C1E"), 
            "corner_radius": 15
        }
        
        # 1. Ventas
        self.card_ventas = ctk.CTkFrame(cards_frame, **card_kwargs)
        self.card_ventas.grid(row=0, column=0, padx=10, pady=5, sticky="nsew")
        self.lbl_ventas_t = ctk.CTkLabel(self.card_ventas, text="📈 Ventas Hoy", font=ctk.CTkFont(size=16, weight="bold"), text_color="#3498db")
        self.lbl_ventas_t.pack(pady=(15, 0))
        self.lbl_ventas_v = ctk.CTkLabel(self.card_ventas, text="$0.0", font=ctk.CTkFont(size=36, weight="bold"))
        self.lbl_ventas_v.pack(pady=(5, 15), expand=True)
        
        # 2. Bajo Stock
        self.card_stock = ctk.CTkFrame(cards_frame, **card_kwargs)
        self.card_stock.grid(row=0, column=1, padx=10, pady=5, sticky="nsew")
        self.lbl_stock_t = ctk.CTkLabel(self.card_stock, text="⚠️ Bajo Stock", font=ctk.CTkFont(size=16, weight="bold"), text_color="#e74c3c")
        self.lbl_stock_t.pack(pady=(15, 0))
        self.lbl_stock_v = ctk.CTkLabel(self.card_stock, text="0", font=ctk.CTkFont(size=36, weight="bold"))
        self.lbl_stock_v.pack(pady=(5, 15), expand=True)
        
        # 3. Cajas
        self.card_cajas = ctk.CTkFrame(cards_frame, **card_kwargs)
        self.card_cajas.grid(row=0, column=2, padx=10, pady=5, sticky="nsew")
        self.lbl_cajas_t = ctk.CTkLabel(self.card_cajas, text="🖥️ Turnos Caja", font=ctk.CTkFont(size=16, weight="bold"), text_color="#2ecc71")
        self.lbl_cajas_t.pack(pady=(15, 0))
        self.lbl_cajas_v = ctk.CTkLabel(self.card_cajas, text="0", font=ctk.CTkFont(size=36, weight="bold"))
        self.lbl_cajas_v.pack(pady=(5, 15), expand=True)
        
        # 4. Total Productos
        self.card_prods = ctk.CTkFrame(cards_frame, **card_kwargs)
        self.card_prods.grid(row=0, column=3, padx=10, pady=5, sticky="nsew")
        self.lbl_prods_t = ctk.CTkLabel(self.card_prods, text="🏷️ Productos", font=ctk.CTkFont(size=16, weight="bold"), text_color="#9b59b6")
        self.lbl_prods_t.pack(pady=(15, 0))
        self.lbl_prods_v = ctk.CTkLabel(self.card_prods, text="0", font=ctk.CTkFont(size=36, weight="bold"))
        self.lbl_prods_v.pack(pady=(5, 15), expand=True)
        
        # --- FILA INFERIOR: Tablas de Reporte ---
        tables_frame = ctk.CTkFrame(self, fg_color="transparent")
        tables_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        tables_frame.grid_rowconfigure(1, weight=1)
        tables_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Layout components
        ctk.CTkLabel(tables_frame, text="🧾 Últimas Ventas (Hoy)", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, pady=(0, 10), padx=10, sticky="w")
        ctk.CTkLabel(tables_frame, text="🔔 Alertas de Restock (Agotándose)", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=1, pady=(0, 10), padx=10, sticky="w")

        # Treeview styling sync
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#1c1c1e", foreground="white", rowheight=35, fieldbackground="#1c1c1e", borderwidth=0, font=("Inter", 12))
        style.map('Treeview', background=[('selected', '#3498db')])
        style.configure("Treeview.Heading", background="#2c3e50", foreground="white", relief="flat", font=("Inter", 12, "bold"), padding=4)
        
        # Tree: Ventas
        self.tree_ventas = ttk.Treeview(tables_frame, columns=("Hora", "Cajero", "Total"), show="headings")
        self.tree_ventas.heading("Hora", text="Hora")
        self.tree_ventas.column("Hora", width=120, anchor="center")
        self.tree_ventas.heading("Cajero", text="Cajero")
        self.tree_ventas.column("Cajero", width=150, anchor="w")
        self.tree_ventas.heading("Total", text="Total Venta")
        self.tree_ventas.column("Total", width=100, anchor="e")
        self.tree_ventas.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        
        # Tree: Stock Bajo
        self.tree_stock = ttk.Treeview(tables_frame, columns=("ID", "Producto", "Cant"), show="headings")
        self.tree_stock.heading("ID", text="#")
        self.tree_stock.column("ID", width=40, anchor="center")
        self.tree_stock.heading("Producto", text="Lista de Producto")
        self.tree_stock.column("Producto", width=250, anchor="w")
        self.tree_stock.heading("Cant", text="Stock")
        self.tree_stock.column("Cant", width=80, anchor="center")
        self.tree_stock.grid(row=1, column=1, sticky="nsew", padx=(10, 0))
        
        self.cargar_resumen()

    def cargar_resumen(self):
        try:
            # Metric 1: Ventas hoy
            hoy_str = datetime.date.today().strftime("%Y-%m-%d")
            ventas_hoy = self.db.fetch_one("SELECT SUM(total) FROM ventas WHERE date(fecha) = ?", (hoy_str,))
            vh = ventas_hoy[0] if ventas_hoy[0] else 0.0
            self.lbl_ventas_v.configure(text=f"${vh:,.2f}")
            
            # Metric 2: Stock bajo
            bajo_stock = self.db.fetch_one("SELECT COUNT(*) FROM productos WHERE stock < 5")
            self.lbl_stock_v.configure(text=str(bajo_stock[0] if bajo_stock else 0))
            
            # Metric 3: Cajas
            cajas_abiertas = self.db.fetch_one("SELECT COUNT(*) FROM caja WHERE estado = 'ABIERTA'")
            self.lbl_cajas_v.configure(text=str(cajas_abiertas[0] if cajas_abiertas else 0))
            
            # Metric 4: Productos
            total_prods = self.db.fetch_one("SELECT COUNT(*) FROM productos")
            self.lbl_prods_v.configure(text=str(total_prods[0] if total_prods else 0))
            
            # Recargar Tabla: Ventas Recientes de Hoy
            for i in self.tree_ventas.get_children(): self.tree_ventas.delete(i)
            query_ventas = """
                SELECT time(v.fecha), u.nombre, v.total 
                FROM ventas v 
                JOIN usuarios u ON v.id_usuario = u.id 
                WHERE date(v.fecha) = ? 
                ORDER BY v.fecha DESC LIMIT 15
            """
            recent_sales = self.db.fetch_all(query_ventas, (hoy_str,))
            for idx, venta in enumerate(recent_sales):
                hora, cajero, total = venta
                self.tree_ventas.insert("", "end", values=(hora, cajero, f"${total:,.2f}"))
                
            # Recargar Tabla: Stock Bajo
            for i in self.tree_stock.get_children(): self.tree_stock.delete(i)
            query_stock = "SELECT id, nombre, stock FROM productos WHERE stock < 5 ORDER BY stock ASC"
            low_stock_items = self.db.fetch_all(query_stock)
            for item in low_stock_items:
                i_id, nombre, stock = item
                self.tree_stock.insert("", "end", values=(i_id, nombre, stock))
                
        except Exception:
            pass
