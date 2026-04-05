import customtkinter as ctk
import datetime
from tkinter import ttk, messagebox

class AdminCaja(ctk.CTkFrame):
    def __init__(self, master, db):
        super().__init__(master)
        self.db = db
        
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure((0, 1), weight=1)
        
        self.lbl_title = ctk.CTkLabel(self, text="📊 Auditoría y Control de Cajas", font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_title.grid(row=0, column=0, columnspan=2, pady=(20, 20), sticky="n")
        
        summary_frame = ctk.CTkFrame(self, fg_color="transparent")
        summary_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 20))
        
        self.lbl_ventas_hoy = ctk.CTkLabel(summary_frame, text="Total Ventas Hoy: $0.00", font=ctk.CTkFont(size=20, weight="bold"), text_color="#3498db")
        self.lbl_ventas_hoy.pack(side="right", padx=20, pady=20)
        
        self.btn_abrir = ctk.CTkButton(summary_frame, text="✅ Abrir Caja a Operador", height=40, font=ctk.CTkFont(size=14, weight="bold"), corner_radius=10, fg_color="#27ae60", hover_color="#2ecc71", command=self.abrir_caja)
        self.btn_abrir.pack(side="left", padx=10, pady=20)
        
        self.btn_cerrar = ctk.CTkButton(summary_frame, text="🔒 Cerrar Asignando Cuadre (Físico)", height=40, font=ctk.CTkFont(size=14, weight="bold"), corner_radius=10, fg_color="#f39c12", hover_color="#e67e22", command=self.cerrar_caja)
        self.btn_cerrar.pack(side="left", padx=10, pady=20)
        

        self.btn_refresh = ctk.CTkButton(summary_frame, text="🔄 Refrescar", height=40, corner_radius=10, fg_color="gray", command=self.cargar_datos)
        self.btn_refresh.pack(side="left", padx=10, pady=20)
        
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#1c1c1e", foreground="white", rowheight=35, fieldbackground="#1c1c1e", borderwidth=0, font=("Inter", 12))
        style.map('Treeview', background=[('selected', '#3498db')])
        style.configure("Treeview.Heading", background="#2c3e50", foreground="white", relief="flat", font=("Inter", 12, "bold"), padding=4)
        
        columnas = ("ID", "Cajero", "Apertura", "Cierre", "Inicial", "Ventas", "Gastos", "Sistema", "Físico", "Descuadre", "Est")
        self.tree = ttk.Treeview(self, columns=columnas, show="headings")
        
        for col in columnas:
            self.tree.heading(col, text=col)
        
        self.tree.column("ID", width=40, anchor="center")
        self.tree.column("Cajero", width=120, anchor="w")
        self.tree.column("Apertura", width=120, anchor="center")
        self.tree.column("Cierre", width=120, anchor="center")
        self.tree.column("Inicial", width=80, anchor="e")
        self.tree.column("Ventas", width=80, anchor="e")
        self.tree.column("Gastos", width=80, anchor="e")
        self.tree.column("Sistema", width=80, anchor="e")
        self.tree.column("Físico", width=80, anchor="e")
        self.tree.column("Descuadre", width=90, anchor="e")
        self.tree.column("Est", width=70, anchor="center")
        
        self.tree.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=20, pady=(0, 20))
        
        self.cargar_datos()

    def cargar_datos(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        # Join caja with usuarios
        query = """
            SELECT c.id, IFNULL(u.usuario, 'Global'), c.fecha_apertura, c.fecha_cierre, 
                   c.monto_inicial, c.monto_final, c.monto_declarado, c.descuadre, c.estado, c.id_usuario
            FROM caja c
            LEFT JOIN usuarios u ON c.id_usuario = u.id
            ORDER BY c.estado ASC, c.id DESC LIMIT 50
        """
        historial = self.db.fetch_all(query)
        
        for h in historial:
            ca_id, user, apertura, cierre, inicial, esperado, fisico, descuadre, estado, uid = h
            
            if cierre:
                v_query = "SELECT SUM(total) FROM ventas WHERE id_usuario = ? AND fecha >= ? AND fecha <= ?"
                v_res = self.db.fetch_one(v_query, (uid, apertura, cierre))
            else:
                v_query = "SELECT SUM(total) FROM ventas WHERE id_usuario = ? AND fecha >= ?"
                v_res = self.db.fetch_one(v_query, (uid, apertura))
                
            ventas = v_res[0] if v_res and v_res[0] else 0.0
            
            # Old 'gastos' logic removed (replaced by accounting module). Set to 0.0 for box audit.
            gastos = 0.0
            
            _apertura = apertura.split(".")[0] if apertura else ""
            _cierre = cierre.split(".")[0] if cierre else ""
            
            item = (
                ca_id, user, _apertura, _cierre,
                f"${inicial:,.2f}",
                f"${ventas:,.2f}",
                f"${gastos:,.2f}",
                f"${esperado:,.2f}" if esperado is not None else "-",
                f"${fisico:,.2f}" if fisico is not None else "-",
                f"${descuadre:,.2f}" if descuadre is not None else "-",
                estado
            )
            self.tree.insert("", "end", values=item)
            
        hoy_str = datetime.date.today().strftime("%Y-%m-%d")
        ventas_hoy = self.db.fetch_one("SELECT SUM(total) FROM ventas WHERE date(fecha) = ?", (hoy_str,))
        total_hoy = ventas_hoy[0] if ventas_hoy[0] else 0.0
        self.lbl_ventas_hoy.configure(text=f"Total Ventas Hoy: ${total_hoy:,.2f}")

    def abrir_caja(self):
        users = self.db.fetch_all("SELECT id, usuario FROM usuarios")
        if not users:
            messagebox.showwarning("Vacío", "No hay usuarios registrados.")
            return
            
        modal = ctk.CTkToplevel(self)
        modal.title("Abrir Turno")
        modal.geometry("350x300")
        modal.grab_set()
        
        ctk.CTkLabel(modal, text="Seleccione el Cajero:", font=ctk.CTkFont(weight="bold")).pack(pady=(20, 5))
        dict_users = {row[1]: row[0] for row in users}
        combo_users = ctk.CTkComboBox(modal, values=list(dict_users.keys()), width=200)
        combo_users.pack(pady=5)
        
        ctk.CTkLabel(modal, text="Sencillo / Base Inicial ($):", font=ctk.CTkFont(weight="bold")).pack(pady=(15, 5))
        ent_monto = ctk.CTkEntry(modal, width=200)
        ent_monto.pack(pady=5)
        ent_monto.insert(0, "0")
        
        def guardar():
            usuario_nombre = combo_users.get()
            uid = dict_users.get(usuario_nombre)
            
            try:
                base = float(ent_monto.get().strip())
                # Ensure previously dangling boxes for this user are force-closed to avoid double open
                self.db.ejecutar_query("UPDATE caja SET estado = 'CERRADA', fecha_cierre = CURRENT_TIMESTAMP WHERE id_usuario = ? AND estado = 'ABIERTA'", (uid,))
                
                self.db.ejecutar_query("INSERT INTO caja (id_usuario, monto_inicial, estado) VALUES (?, ?, 'ABIERTA')", (uid, base))
                messagebox.showinfo("Caja Abierta", f"Turno habilitado para {usuario_nombre} con una base de ${base:,.2f}")
                self.cargar_datos()
                modal.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error abriendo caja: {e}")
                
        ctk.CTkButton(modal, text="✅ Abrir Turno", font=ctk.CTkFont(weight="bold"), fg_color="#27ae60", hover_color="#2ecc71", command=guardar).pack(pady=20)


    def cerrar_caja(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atención", "Seleccione una caja en estado ABIERTA de la lista.")
            return
        
        item = self.tree.item(sel[0])['values']
        ca_id = item[0]
        cajero = item[1]
        estado = item[10]
        
        if estado == "CERRADA":
            messagebox.showinfo("Caja Cerrada", "La caja seleccionada ya se encuentra cerrada.")
            return
            
        dialog_f = ctk.CTkInputDialog(text=f"Turno de {cajero}:\n\nIngrese la suma de Sencillo y Billetes que el empleado reportó que existe actualmente en el cajón:", title="Arqueo / Cierre Físico")
        efectivo_str = dialog_f.get_input()
        if not efectivo_str: return
        try:
            efectivo_declarado = float(efectivo_str)
        except Exception:
            messagebox.showerror("Error", "Efectivo inválido.")
            return
            
        if messagebox.askyesno("Confirmar Cierre", f"¿Sellar la caja actual de {cajero}?\nFísico Ingresado: ${efectivo_declarado:,.2f}"):
            caja = self.db.fetch_one("SELECT fecha_apertura, id_usuario, monto_inicial FROM caja WHERE id = ?", (ca_id,))
            if not caja: return
            
            apertura, uid, monto_ini = caja
            
            query_ventas = "SELECT SUM(total) FROM ventas WHERE id_usuario = ? AND fecha >= ?"
            suma = self.db.fetch_one(query_ventas, (uid, apertura))
            total_ventas = suma[0] if suma[0] else 0.0
            
            total_gastos = 0.0
            
            monto_esperado = monto_ini + total_ventas - total_gastos
            descuadre = efectivo_declarado - monto_esperado
            
            # Close via admin arqueo.
            self.db.ejecutar_query("UPDATE caja SET fecha_cierre = CURRENT_TIMESTAMP, monto_final = ?, monto_declarado = ?, descuadre = ?, estado = 'CERRADA' WHERE id = ?", (monto_esperado, efectivo_declarado, descuadre, ca_id))
            messagebox.showinfo("Turno Clausurado", f"Resultados del Turno:\n\nVentas: ${total_ventas:,.2f}\nGastos: ${total_gastos:,.2f}\nDebía existir: ${monto_esperado:,.2f}\nEntregado Físico: ${efectivo_declarado:,.2f}\n\nBalance Final de Caja (Descuadre): ${descuadre:,.2f}")
            self.cargar_datos()
