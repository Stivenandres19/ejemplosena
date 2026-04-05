import customtkinter as ctk
from tkinter import ttk, messagebox

class AdminInventario(ctk.CTkFrame):
    def __init__(self, master, db):
        super().__init__(master)
        self.db = db
        
        # Grid layout for this frame
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure((0, 1), weight=1)
        
        # Top toolbar
        self.lbl_title = ctk.CTkLabel(self, text="📦 Gestión de Inventario", font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_title.grid(row=0, column=0, columnspan=2, pady=(30, 20), sticky="n")
        
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, columnspan=2, sticky="ew", padx=30, pady=(0, 20))
        
        self.btn_new_cat = ctk.CTkButton(toolbar, text="📂 Nueva Categoría", height=40, font=ctk.CTkFont(size=14, weight="bold"), corner_radius=10, command=self.modal_nueva_categoria)
        self.btn_new_cat.pack(side="left", padx=(0, 10))
        
        self.btn_new_prod = ctk.CTkButton(toolbar, text="➕ Nuevo Producto", height=40, font=ctk.CTkFont(size=14, weight="bold"), corner_radius=10, fg_color="#27ae60", hover_color="#2ecc71", command=self.modal_nuevo_producto)
        self.btn_new_prod.pack(side="left")
        
        # Filtros
        filtro_frame = ctk.CTkFrame(self, fg_color=("gray90", "gray15"), corner_radius=10)
        filtro_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=30, pady=(0, 15))
        
        self.ent_search = ctk.CTkEntry(filtro_frame, placeholder_text="🔍 Buscar por nombre o código...", height=40, width=350, corner_radius=8)
        self.ent_search.pack(side="left", padx=15, pady=15)
        self.ent_search.bind("<KeyRelease>", lambda e: self.cargar_productos())
        
        self.combo_filtro_stock = ctk.CTkComboBox(
            filtro_frame, 
            values=["Todos los Productos", "Con Stock Disponible", "Sin Stock (Agotados)"], 
            height=40,
            width=200,
            command=lambda e: self.cargar_productos()
        )
        self.combo_filtro_stock.pack(side="left", padx=10)
        
        self.btn_refresh = ctk.CTkButton(filtro_frame, text="🔄 Actualizar", fg_color="gray", height=40, corner_radius=8, command=self.cargar_productos)
        self.btn_refresh.pack(side="right", padx=15)

        # Style standard Treeview for better dark mode compatibility
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#1c1c1e", foreground="white", rowheight=35, fieldbackground="#1c1c1e", borderwidth=0, font=("Inter", 13))
        style.map('Treeview', background=[('selected', '#3498db')])
        style.configure("Treeview.Heading", background="#2c3e50", foreground="white", relief="flat", font=("Inter", 13, "bold"), padding=5)

        # Products Table
        columnas = ("ID", "Cód. Barras", "Nombre", "Categoría", "Stock", "P. Compra", "P. Venta")
        self.tree = ttk.Treeview(self, columns=columnas, show="headings")
        
        # Define headings
        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor="center")
            
        self.tree.column("Nombre", width=250, anchor="w")
        self.tree.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=20, pady=(0, 20))
        
        # Initial data load
        self.cargar_productos()

    def cargar_productos(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        search_term = self.ent_search.get().lower().strip()
        filtro_stock = self.combo_filtro_stock.get()
        
        query = """
            SELECT p.id, p.codigo_barras, p.nombre, c.nombre as categoria, 
                   p.stock, p.precio_compra, p.precio_venta 
            FROM productos p 
            LEFT JOIN categorias c ON p.id_categoria = c.id
            WHERE 1=1
        """
        params = []
        
        if filtro_stock == "Con Stock Disponible":
            query += " AND p.stock > 0"
        elif filtro_stock == "Sin Stock (Agotados)":
            query += " AND p.stock <= 0"
            
        if search_term:
            query += " AND (LOWER(p.nombre) LIKE ? OR p.codigo_barras LIKE ?)"
            params.extend([f"%{search_term}%", f"%{search_term}%"])
            
        productos = self.db.fetch_all(query, params)
        for p in productos:
            self.tree.insert("", "end", values=p)

    def modal_nueva_categoria(self):
        dialog = ctk.CTkInputDialog(text="Ingrese el nombre de la nueva categoría:", title="Nueva Categoría")
        nombre = dialog.get_input()
        if nombre:
            try:
                self.db.ejecutar_query("INSERT INTO categorias (nombre) VALUES (?)", (nombre,))
                messagebox.showinfo("Éxito", f"Categoría '{nombre}' creada satisfactoriamente.")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo crear: {str(e)}")

    def modal_nuevo_producto(self):
        cats = self.db.fetch_all("SELECT id, nombre FROM categorias")
        if not cats:
            messagebox.showwarning("Atención", "Debe crear al menos una categoría primero.")
            return
            
        modal = ctk.CTkToplevel(self)
        modal.title("Nuevo Producto")
        modal.geometry("400x550")
        modal.grab_set() # Focus modal
        
        ctk.CTkLabel(modal, text="Código de Barras").pack(pady=(10,0))
        ent_cod = ctk.CTkEntry(modal, width=250)
        ent_cod.pack(pady=5)
        
        ctk.CTkLabel(modal, text="Nombre del Producto").pack(pady=(10,0))
        ent_nom = ctk.CTkEntry(modal, width=250)
        ent_nom.pack(pady=5)
        
        ctk.CTkLabel(modal, text="Categoría").pack(pady=(10,0))
        # Dropdown logic
        cat_dict = {c[1]: c[0] for c in cats}
        combo_cat = ctk.CTkComboBox(modal, values=list(cat_dict.keys()), width=250)
        combo_cat.pack(pady=5)
        
        ctk.CTkLabel(modal, text="Stock Inicial").pack(pady=(10,0))
        ent_stock = ctk.CTkEntry(modal, width=250)
        ent_stock.pack(pady=5)
        ent_stock.insert(0, "0")
        
        ctk.CTkLabel(modal, text="Precio Compra").pack(pady=(10,0))
        ent_compra = ctk.CTkEntry(modal, width=250)
        ent_compra.pack(pady=5)
        ent_compra.insert(0, "0.0")
        
        ctk.CTkLabel(modal, text="Precio Venta").pack(pady=(10,0))
        ent_venta = ctk.CTkEntry(modal, width=250)
        ent_venta.pack(pady=5)
        
        def guardar():
            try:
                stock_val = int(ent_stock.get())
                compra_val = float(ent_compra.get())
                venta_val = float(ent_venta.get())
                id_cat = cat_dict[combo_cat.get()]
                
                self.db.ejecutar_query(
                    "INSERT INTO productos (codigo_barras, nombre, id_categoria, precio_compra, precio_venta, stock) VALUES (?, ?, ?, ?, ?, ?)",
                    (ent_cod.get(), ent_nom.get(), id_cat, compra_val, venta_val, stock_val)
                )
                messagebox.showinfo("Éxito", "Producto agregado con éxito.")
                self.cargar_productos()
                modal.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar. Revise los datos. \n{str(e)}")

        btn_save = ctk.CTkButton(modal, text="Guardar Producto", command=guardar)
        btn_save.pack(pady=30)
