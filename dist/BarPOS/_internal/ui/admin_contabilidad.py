import customtkinter as ctk
from tkinter import ttk, messagebox
import datetime

class AdminContabilidad(ctk.CTkFrame):
    def __init__(self, master, db):
        super().__init__(master)
        self.db = db
        
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure((0, 1), weight=1)
        
        self.lbl_title = ctk.CTkLabel(self, text="📊 Contabilidad y Flujo de Caja", font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_title.grid(row=0, column=0, columnspan=2, pady=(20, 10), sticky="n")
        
        # FILTROS
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.grid(row=1, column=0, columnspan=2, pady=(0, 20))
        
        hoy_str = datetime.date.today().strftime("%Y-%m-%d")
        
        ctk.CTkLabel(filter_frame, text="Desde (YYYY-MM-DD):", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(10, 5))
        self.ent_desde = ctk.CTkEntry(filter_frame, width=120)
        self.ent_desde.pack(side="left", padx=5)
        self.ent_desde.insert(0, hoy_str)
        
        ctk.CTkLabel(filter_frame, text="Hasta:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(20, 5))
        self.ent_hasta = ctk.CTkEntry(filter_frame, width=120)
        self.ent_hasta.pack(side="left", padx=5)
        self.ent_hasta.insert(0, hoy_str)
        
        self.btn_filtrar = ctk.CTkButton(filter_frame, text="🔍 Aplicar Filtro", command=self.cargar_datos)
        self.btn_filtrar.pack(side="left", padx=20)
        
        # Tarjetas de KPI
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 20))
        cards_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        cargs = {"corner_radius": 15, "fg_color": ("gray90", "#1C1C1E")}
        
        # Ingresos
        self.c_ingresos = ctk.CTkFrame(cards_frame, **cargs)
        self.c_ingresos.grid(row=0, column=0, padx=10, sticky="nsew")
        ctk.CTkLabel(self.c_ingresos, text="💰 Total Ingresos", font=ctk.CTkFont(size=16, weight="bold"), text_color="#3498db").pack(pady=(15, 0))
        self.lbl_ingresos = ctk.CTkLabel(self.c_ingresos, text="$0.0", font=ctk.CTkFont(size=36, weight="bold"))
        self.lbl_ingresos.pack(pady=(5, 15))
        
        # Egresos
        self.c_egresos = ctk.CTkFrame(cards_frame, **cargs)
        self.c_egresos.grid(row=0, column=1, padx=10, sticky="nsew")
        ctk.CTkLabel(self.c_egresos, text="📉 Total Egresos", font=ctk.CTkFont(size=16, weight="bold"), text_color="#e74c3c").pack(pady=(15, 0))
        self.lbl_egresos = ctk.CTkLabel(self.c_egresos, text="$0.0", font=ctk.CTkFont(size=36, weight="bold"))
        self.lbl_egresos.pack(pady=(5, 15))
        
        # Utilidad
        self.c_neto = ctk.CTkFrame(cards_frame, **cargs)
        self.c_neto.grid(row=0, column=2, padx=10, sticky="nsew")
        ctk.CTkLabel(self.c_neto, text="💵 Utilidad Neta", font=ctk.CTkFont(size=16, weight="bold"), text_color="white").pack(pady=(15, 0))
        self.lbl_neto = ctk.CTkLabel(self.c_neto, text="$0.0", font=ctk.CTkFont(size=36, weight="bold"))
        self.lbl_neto.pack(pady=(5, 15))
        
        # TABLA
        table_frame = ctk.CTkFrame(self, fg_color="transparent")
        table_frame.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=20, pady=(0, 20))
        table_frame.grid_rowconfigure(1, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        actions = ctk.CTkFrame(table_frame, fg_color="transparent")
        actions.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        self.btn_ing_man = ctk.CTkButton(actions, text="➕ Agregar Ingreso Extra", fg_color="#2ecc71", hover_color="#27ae60", command=self.modal_ingreso)
        self.btn_ing_man.pack(side="left", padx=(0, 10))
        self.btn_egr_man = ctk.CTkButton(actions, text="➖ Registrar Egreso", fg_color="#e74c3c", hover_color="#c0392b", command=self.modal_egreso)
        self.btn_egr_man.pack(side="left")
        
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#1c1c1e", foreground="white", rowheight=35, fieldbackground="#1c1c1e", borderwidth=0, font=("Inter", 12))
        style.map('Treeview', background=[('selected', '#3498db')])
        style.configure("Treeview.Heading", background="#2c3e50", foreground="white", relief="flat", font=("Inter", 12, "bold"), padding=4)
        
        self.tree = ttk.Treeview(table_frame, columns=("Fecha", "Tipo", "Concepto", "Monto"), show="headings")
        self.tree.heading("Fecha", text="Fecha de Movimiento")
        self.tree.column("Fecha", width=150, anchor="center")
        self.tree.heading("Tipo", text="Naturaleza")
        self.tree.column("Tipo", width=100, anchor="center")
        self.tree.heading("Concepto", text="Concepto contable")
        self.tree.column("Concepto", width=400, anchor="w")
        self.tree.heading("Monto", text="Monto ($)")
        self.tree.column("Monto", width=120, anchor="e")
        self.tree.grid(row=1, column=0, sticky="nsew")

        self.cargar_datos()

    def cargar_datos(self):
        desde = self.ent_desde.get().strip()
        hasta = self.ent_hasta.get().strip()
        
        if not desde or not hasta:
            messagebox.showwarning("Atención", "Especifique el rango de fechas.")
            return

        for i in self.tree.get_children():
            self.tree.delete(i)
            
        # Unified query logic
        query = """
            SELECT 'INGRESO', 'Venta Registrada (POS) #' || id, total, fecha 
            FROM ventas 
            WHERE date(fecha) BETWEEN ? AND ?
            
            UNION ALL
            
            SELECT tipo, concepto, monto, fecha
            FROM movimientos_extra
            WHERE date(fecha) BETWEEN ? AND ?
            
            ORDER BY fecha DESC
        """
        
        try:
            resultados = self.db.fetch_all(query, (desde, hasta, desde, hasta))
        except Exception as e:
            messagebox.showerror("Error SQL", f"Revise el formato de fechas.\n{e}")
            return
            
        tot_ing = 0.0
        tot_egr = 0.0
        
        for reg in resultados:
            tipo, concepto, monto, fecha = reg
            m_f = float(monto) if monto else 0.0
            
            if tipo == 'INGRESO':
                tot_ing += m_f
            else:
                tot_egr += m_f
                
            self.tree.insert("", "end", values=(fecha, tipo, concepto, f"${m_f:,.2f}"))
            
        self.lbl_ingresos.configure(text=f"${tot_ing:,.2f}")
        self.lbl_egresos.configure(text=f"${tot_egr:,.2f}")
        
        neto = tot_ing - tot_egr
        self.lbl_neto.configure(text=f"${neto:,.2f}")
        
        if neto > 0:
            self.c_neto.configure(fg_color="#004d00") # Dark Green
            self.lbl_neto.configure(text_color="#2ecc71")
        elif neto < 0:
            self.c_neto.configure(fg_color="#4d0000") # Dark Red
            self.lbl_neto.configure(text_color="#e74c3c")
        else:
            self.c_neto.configure(fg_color=("#1C1C1E"))
            self.lbl_neto.configure(text_color="white")

    def registrar_movimiento(self, tipo):
        concept = "Egreso / Gasto Operativo" if tipo == 'EGRESO' else "Ingreso Extraordinario"
        
        dialog_con = ctk.CTkInputDialog(text=f"¿Por concepto de qué se está realizando este {tipo}?\n(Ej. Faltante, Nómina, Alquiler Local, Inversión):", title=concept)
        concepto = dialog_con.get_input()
        if not concepto: return
        
        dialog_monto = ctk.CTkInputDialog(text=f"¿Cuál es el monto exacto del {tipo}?\n(En Pesos/Dólares numéricos):", title="Monto")
        monto_str = dialog_monto.get_input()
        if not monto_str: return
        try:
            monto = float(monto_str)
            self.db.ejecutar_query("INSERT INTO movimientos_extra (tipo, concepto, monto) VALUES (?, ?, ?)", (tipo, concepto, monto))
            messagebox.showinfo("Éxito", f"{tipo} por ${monto:,.2f} registrado exitosamente a la contabilidad global.")
            self.cargar_datos()
        except Exception:
            messagebox.showerror("Error", "Monto numérico no válido.")

    def modal_ingreso(self):
        self.registrar_movimiento('INGRESO')
        
    def modal_egreso(self):
        self.registrar_movimiento('EGRESO')
