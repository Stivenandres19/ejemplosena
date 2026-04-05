import customtkinter as ctk
import datetime
from tkinter import ttk, messagebox
from utils.printer import Printer

class DashboardCajero(ctk.CTkToplevel):
    def __init__(self, master, db, user_nombre, user_id, logout_callback=None, is_subwindow=False):
        super().__init__(master)
        
        self.db = db
        self.user_nombre = user_nombre
        self.user_id = user_id
        self.logout_callback = logout_callback
        self.is_subwindow = is_subwindow
        
        self.printer = Printer(self.db)
        
        self.title("Terminal de Ventas - POS Avanzado")
        self.geometry("1100x850")
        
        # UI Weights
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        
        self.cart = [] 
        self.current_mesa_id = None
        self.total_var = 0.0
        
        # Check active register
        self.caja_activa = self.db.fetch_one("SELECT id FROM caja WHERE id_usuario = ? AND estado = 'ABIERTA'", (self.user_id,))
        
        # Top Bar
        self.top_frame = ctk.CTkFrame(self, height=60, corner_radius=0)
        self.top_frame.grid(row=0, column=0, columnspan=2, sticky="ew")
        
        from PIL import Image
        import os
        logo_img = None
        try:
            ruta_logo = self.db.fetch_one("SELECT ruta_logo FROM configuracion")[0]
            if ruta_logo and os.path.exists(ruta_logo):
                pil_img = Image.open(ruta_logo)
                logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(40, 40))
        except Exception:
            pass

        if logo_img:
            self.lbl_logo = ctk.CTkLabel(self.top_frame, text="", image=logo_img)
            self.lbl_logo.pack(side="left", padx=(20, 5), pady=10)

        self.lbl_title = ctk.CTkLabel(self.top_frame, text=f"Cajero: {self.user_nombre}", font=ctk.CTkFont(size=18, weight="bold"))
        self.lbl_title.pack(side="left", padx=5, pady=15)
        
        self.lbl_time = ctk.CTkLabel(self.top_frame, text="", font=ctk.CTkFont(size=18))
        self.lbl_time.pack(side="right", padx=20, pady=15)
        self.update_clock()
        
        # Mesa Selector Bar
        self.mesa_frame = ctk.CTkScrollableFrame(self, height=60, orientation="horizontal", corner_radius=0, fg_color="#1E1E1E")
        self.mesa_frame.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.mesas_buttons = {}

        # Left Panel (Cart & entry)
        self.left_frame = ctk.CTkFrame(self, fg_color=("gray90", "gray13"), corner_radius=15)
        self.left_frame.grid(row=2, column=0, sticky="nsew", padx=(20, 10), pady=20)
        self.left_frame.grid_rowconfigure(1, weight=1)
        self.left_frame.grid_columnconfigure(0, weight=1)
        
        self.entry_barcode = ctk.CTkEntry(self.left_frame, placeholder_text="🔍 Escanee o ingrese código de barras...", height=50, font=ctk.CTkFont(size=18), corner_radius=10)
        self.entry_barcode.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        self.entry_barcode.bind("<Return>", self.process_barcode)
        
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#1c1c1e", foreground="white", rowheight=40, fieldbackground="#1c1c1e", borderwidth=0, font=("Inter", 13))
        style.map('Treeview', background=[('selected', '#3498db')])
        style.configure("Treeview.Heading", background="#2c3e50", foreground="white", relief="flat", font=("Inter", 13, "bold"), padding=5)
        
        self.tree_cart = ttk.Treeview(self.left_frame, columns=("ID", "Producto", "CANT", "Precio", "Subtotal"), show="headings")
        self.tree_cart.heading("ID", text="#")
        self.tree_cart.column("ID", width=40, anchor="center")
        self.tree_cart.heading("Producto", text="Producto")
        self.tree_cart.column("Producto", width=350, anchor="w")
        self.tree_cart.heading("CANT", text="CANT")
        self.tree_cart.column("CANT", width=70, anchor="center")
        self.tree_cart.heading("Precio", text="Precio Unit.")
        self.tree_cart.column("Precio", width=120, anchor="e")
        self.tree_cart.heading("Subtotal", text="Subtotal")
        self.tree_cart.column("Subtotal", width=120, anchor="e")
        self.tree_cart.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # Right Panel (Actions & Total)
        self.right_frame = ctk.CTkFrame(self, width=350, fg_color=("gray90", "gray13"), corner_radius=15)
        self.right_frame.grid(row=2, column=1, sticky="nsew", padx=(10, 20), pady=20)
        
        self.total_card = ctk.CTkFrame(self.right_frame, fg_color=("gray85", "#0d0d0d"), corner_radius=15)
        self.total_card.pack(pady=20, padx=20, fill="x")
        
        self.lbl_selected_mesa = ctk.CTkLabel(self.total_card, text="Mesa: -", font=ctk.CTkFont(size=14, weight="bold"), text_color="#3498db")
        self.lbl_selected_mesa.pack(pady=(10, 0))
        
        self.lbl_total_text = ctk.CTkLabel(self.total_card, text="TOTAL A PAGAR", font=ctk.CTkFont(size=20, weight="bold"), text_color="gray60")
        self.lbl_total_text.pack(pady=(5, 0))
        
        self.lbl_total = ctk.CTkLabel(self.total_card, text="$0.00", font=ctk.CTkFont(size=56, weight="bold"), text_color="#2ecc71")
        self.lbl_total.pack(pady=(5, 20))
        
        self.btn_save_table = ctk.CTkButton(self.right_frame, text="⏳ Guardar en Mesa", height=50, font=ctk.CTkFont(size=18, weight="bold"), corner_radius=10, fg_color="#f39c12", hover_color="#e67e22", command=self.guardar_mesa)
        self.btn_save_table.pack(pady=(10, 10), fill="x", padx=30)

        self.btn_pay = ctk.CTkButton(self.right_frame, text="💳 Cobrar Mesa", height=60, font=ctk.CTkFont(size=22, weight="bold"), corner_radius=10, fg_color="#27ae60", hover_color="#2ecc71", command=self.cobrar)
        self.btn_pay.pack(pady=(10, 20), fill="x", padx=30)
        
        self.btn_clear = ctk.CTkButton(self.right_frame, text="🗑️ Vaciar Mesa", height=40, font=ctk.CTkFont(size=16, weight="bold"), corner_radius=10, fg_color="transparent", border_width=2, border_color="#e74c3c", hover_color="#c0392b", command=self.anular)
        self.btn_clear.pack(pady=5, fill="x", padx=30)
        
        btn_txt = "⬅️ Volver al Admin" if self.is_subwindow else "🚪 Cerrar Sesión"
        self.btn_logout = ctk.CTkButton(self.right_frame, text=btn_txt, height=40, font=ctk.CTkFont(size=16), corner_radius=10, fg_color="transparent", border_width=2, border_color="gray50", hover_color="gray40", command=self.cerrar_vista)
        self.btn_logout.pack(pady=(20, 10), fill="x", padx=30)
        
        self.entry_barcode.focus_set()
        
        # Load tables data and UI elements after components are built
        self.cargar_mesas_ui()

    def str_to_float(self, val):
        return float(val) if val else 0.0

    def cargar_mesas_ui(self):
        for widget in self.mesa_frame.winfo_children():
            widget.destroy()
        
        self.mesas_buttons = {}
        mesas = self.db.fetch_all("SELECT id, nombre, estado FROM mesas")
        
        for m in mesas:
            m_id, m_nombre, m_estado = m
            # Elegir color por estado: Ocupada = Naranja (Alerta) o Rojo. Libre = Gris/Transparente
            color = "#e67e22" if m_estado == 'OCUPADA' else "gray30"
            btn = ctk.CTkButton(self.mesa_frame, text=f"{m_nombre}", height=40, fg_color=color,
                                font=ctk.CTkFont(size=14, weight="bold"),
                                command=lambda mid=m_id, nom=m_nombre: self.seleccionar_mesa(mid, nom))
            btn.pack(side="left", padx=5, pady=5)
            self.mesas_buttons[m_id] = btn
            
        if mesas and not self.current_mesa_id:
            # Auto-select the first table ('Barra' usually)
            self.seleccionar_mesa(mesas[0][0], mesas[0][1])

    def seleccionar_mesa(self, mesa_id, mesa_nombre):
        self.current_mesa_id = mesa_id
        self.lbl_selected_mesa.configure(text=f"Mesa: {mesa_nombre}")
        self.cargar_carrito_desde_bdd(mesa_id)
        self.entry_barcode.focus_set()

    def cargar_carrito_desde_bdd(self, mesa_id):
        self.cart = []
        # Find active order
        pedido = self.db.fetch_one("SELECT id FROM pedidos_mesa WHERE id_mesa = ? AND estado = 'PENDIENTE'", (mesa_id,))
        if pedido:
            detalles = self.db.fetch_all("SELECT d.id_producto, p.nombre, d.cantidad, d.precio_unitario, d.subtotal FROM detalle_pedidos d JOIN productos p ON d.id_producto = p.id WHERE d.id_pedido = ?", (pedido[0],))
            for d in detalles:
                self.cart.append({'id': d[0], 'nombre': d[1], 'qty': d[2], 'precio': float(d[3]), 'subtotal': float(d[4])})
        
        self.refresh_cart()

    def guardar_mesa(self):
        if not self.current_mesa_id:
            messagebox.showwarning("Atención", "Seleccione una mesa primero.")
            return

        # Always check if there's an open order
        pedido = self.db.fetch_one("SELECT id FROM pedidos_mesa WHERE id_mesa = ? AND estado = 'PENDIENTE'", (self.current_mesa_id,))
        
        try:
            cursor = self.db.connect().cursor()
            if not self.cart:
                # If cart is empty, close the order and free table
                if pedido:
                    cursor.execute("DELETE FROM detalle_pedidos WHERE id_pedido = ?", (pedido[0],))
                    cursor.execute("DELETE FROM pedidos_mesa WHERE id = ?", (pedido[0],))
                cursor.execute("UPDATE mesas SET estado = 'LIBRE' WHERE id = ?", (self.current_mesa_id,))
                cursor.connection.commit()
                self.cargar_mesas_ui()
                messagebox.showinfo("Mesa Vacía", "Mesa liberada correctamente.")
                return

            if not pedido:
                cursor.execute("INSERT INTO pedidos_mesa (id_mesa, estado) VALUES (?, 'PENDIENTE')", (self.current_mesa_id,))
                pedido_id = cursor.lastrowid
            else:
                pedido_id = pedido[0]
                cursor.execute("DELETE FROM detalle_pedidos WHERE id_pedido = ?", (pedido_id,))

            for item in self.cart:
                cursor.execute("INSERT INTO detalle_pedidos (id_pedido, id_producto, cantidad, precio_unitario, subtotal) VALUES (?, ?, ?, ?, ?)",
                            (pedido_id, item['id'], item['qty'], item['precio'], item['subtotal']))
            
            cursor.execute("UPDATE mesas SET estado = 'OCUPADA' WHERE id = ?", (self.current_mesa_id,))
            cursor.connection.commit()
            self.cargar_mesas_ui()
            # Restore selection color logic
            self.entry_barcode.focus_set()
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando mesa: {e}")

    def cerrar_vista(self):
        if self.is_subwindow:
            self.destroy()
        else:
            if self.logout_callback:
                self.logout_callback(self)

    def update_clock(self):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.lbl_time.configure(text=now)
        self.after(1000, self.update_clock)
        
    def process_barcode(self, event):
        codigo = self.entry_barcode.get().strip()
        self.entry_barcode.delete(0, 'end')
        if not codigo: return
        
        prod = self.db.fetch_one("SELECT id, nombre, precio_venta, stock FROM productos WHERE codigo_barras = ?", (codigo,))
        if prod:
            pid, nombre, precio, stock = prod
            exists = False
            for item in self.cart:
                if item['id'] == pid:
                    # Permitir oversell en un bar para evitar bloqueos durante una noche concurrida. Si desean bloqueos, usar el if stock comentado.
                    item['qty'] += 1
                    item['subtotal'] = item['qty'] * item['precio']
                    exists = True
                    break
            
            if not exists:
                self.cart.append({'id': pid, 'nombre': nombre, 'qty': 1, 'precio': float(precio), 'subtotal': float(precio)})
            
            self.refresh_cart()
        else:
            messagebox.showerror("No Encontrado", f"Código {codigo} no existe.")
        self.after(100, lambda: self.entry_barcode.focus_set())
        
    def refresh_cart(self):
        for i in self.tree_cart.get_children():
            self.tree_cart.delete(i)
            
        self.total_var = 0.0
        for i, item in enumerate(self.cart, start=1):
            self.tree_cart.insert("", "end", values=(i, item['nombre'], item['qty'], f"${item['precio']:,.2f}", f"${item['subtotal']:,.2f}"))
            self.total_var += item['subtotal']
            
        self.lbl_total.configure(text=f"${self.total_var:,.2f}")

    def anular(self):
        if messagebox.askyesno("Confirmar", "¿Seguro que desea vaciar la comanda de esta mesa?"):
            self.cart = []
            self.guardar_mesa() # Esto liberará la mesa según la lógica
            self.refresh_cart()
            self.entry_barcode.focus_set()

    def cobrar(self):
        if not self.cart:
            messagebox.showwarning("Atención", "La orden está vacía.")
            self.entry_barcode.focus_set()
            return
            
        if not self.caja_activa:
            messagebox.showerror("Caja Cerrada", "NO tienes caja abierta. Solicita Apertura al Admin.")
            self.entry_barcode.focus_set()
            return
            
        try:
            cursor = self.db.connect().cursor()
            
            # Registrar Venta en Finanzas
            cursor.execute("INSERT INTO ventas (id_usuario, total) VALUES (?, ?)", (self.user_id, self.total_var))
            id_venta = cursor.lastrowid
            
            for item in self.cart:
                cursor.execute("INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal) VALUES (?, ?, ?, ?, ?)",
                    (id_venta, item['id'], item['qty'], item['precio'], item['subtotal']))
                cursor.execute("UPDATE productos SET stock = stock - ? WHERE id = ?", (item['qty'], item['id']))
            
            # Marcar Pedido de Mesa como Pagado
            pedido = cursor.execute("SELECT id FROM pedidos_mesa WHERE id_mesa = ? AND estado = 'PENDIENTE'", (self.current_mesa_id,)).fetchone()
            if pedido:
                cursor.execute("UPDATE pedidos_mesa SET estado = 'PAGADO' WHERE id = ?", (pedido[0],))
            
            # Liberar Mesa
            cursor.execute("UPDATE mesas SET estado = 'LIBRE' WHERE id = ?", (self.current_mesa_id,))
            cursor.connection.commit()
            
            # Fetch mesa_nombre 
            mesa_nombre = self.lbl_selected_mesa.cget("text").replace("Mesa: ", "")
            
            self.printer.print_ticket(self.user_nombre, self.cart, self.total_var, id_venta, mesa_nombre)
            messagebox.showinfo("Éxito", f"Venta procesada con éxito a la Mesa.")
            self.cart = []
            self.refresh_cart()
            self.cargar_mesas_ui()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error procesando: {e}")
        
        self.entry_barcode.focus_set()
