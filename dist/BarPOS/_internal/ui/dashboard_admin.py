import customtkinter as ctk

class DashboardAdmin(ctk.CTkToplevel):
    def __init__(self, master, db, user_nombre, logout_callback, user_id):
        super().__init__(master)
        self.db = db
        self.user_nombre = user_nombre
        self.logout_callback = logout_callback
        self.user_id = user_id
        
        self.title("Panel de Administración - POS")
        self.geometry("1000x700")
        
        # Withdraw the root if it was passed (though here we might just run normally)
        # self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(7, weight=1)
        
        from PIL import Image
        import os
        
        # Determine if there is a logo
        logo_img = None
        try:
            ruta_logo = self.db.fetch_one("SELECT ruta_logo FROM configuracion")[0]
            if ruta_logo and os.path.exists(ruta_logo):
                pil_img = Image.open(ruta_logo)
                logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(120, 120))
        except Exception:
            pass
        
        if logo_img:
            self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="", image=logo_img)
        else:
            self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Admin POS", font=ctk.CTkFont(size=20, weight="bold"))
            
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.btn_dashboard = ctk.CTkButton(self.sidebar_frame, text=" 🏠 Inicio", height=40, font=ctk.CTkFont(size=14), corner_radius=8, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("inicio"))
        self.btn_dashboard.grid(row=1, column=0, padx=20, pady=(10, 5), sticky="ew")
        
        self.btn_inventario = ctk.CTkButton(self.sidebar_frame, text=" 📦 Inventario", height=40, font=ctk.CTkFont(size=14), corner_radius=8, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("inventario"))
        self.btn_inventario.grid(row=2, column=0, padx=20, pady=5, sticky="ew")
        
        self.btn_usuarios = ctk.CTkButton(self.sidebar_frame, text=" 👥 Usuarios", height=40, font=ctk.CTkFont(size=14), corner_radius=8, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("usuarios"))
        self.btn_usuarios.grid(row=3, column=0, padx=20, pady=5, sticky="ew")
        
        self.btn_caja = ctk.CTkButton(self.sidebar_frame, text=" 💰 Cajas", height=40, font=ctk.CTkFont(size=14), corner_radius=8, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("caja"))
        self.btn_caja.grid(row=4, column=0, padx=20, pady=5, sticky="ew")
        
        self.btn_contabilidad = ctk.CTkButton(self.sidebar_frame, text=" 📊 Contabilidad", height=40, font=ctk.CTkFont(size=14), corner_radius=8, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("contabilidad"))
        self.btn_contabilidad.grid(row=5, column=0, padx=20, pady=5, sticky="ew")
        
        self.btn_informes = ctk.CTkButton(self.sidebar_frame, text=" 📉 Informes", height=40, font=ctk.CTkFont(size=14), corner_radius=8, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("informes"))
        self.btn_informes.grid(row=6, column=0, padx=20, pady=5, sticky="ew")
        
        self.btn_config = ctk.CTkButton(self.sidebar_frame, text=" ⚙️ Configuración", height=40, font=ctk.CTkFont(size=14), corner_radius=8, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w", command=lambda: self.select_frame("config"))
        self.btn_config.grid(row=7, column=0, padx=20, pady=(5, 20), sticky="ew")
        
        # Call to action button at bottom of functional items
        self.btn_pos = ctk.CTkButton(self.sidebar_frame, text="🛒 Terminal de Venta", height=45, font=ctk.CTkFont(size=15, weight="bold"), corner_radius=10, fg_color="#27ae60", hover_color="#2ecc71", command=self.abrir_terminal)
        self.btn_pos.grid(row=8, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        self.lbl_user = ctk.CTkLabel(self.sidebar_frame, text=f"👤 {self.user_nombre}", font=ctk.CTkFont(size=13))
        self.lbl_user.grid(row=9, column=0, padx=20, pady=10, sticky="s")
        
        self.btn_logout = ctk.CTkButton(self.sidebar_frame, text="🚪 Cerrar Sesión", height=35, corner_radius=8, fg_color="#c0392b", hover_color="#e74c3c", command=self.cerrar_sesion)
        self.btn_logout.grid(row=10, column=0, padx=20, pady=15, sticky="swe")
        
        # Main content container
        self.main_container = ctk.CTkFrame(self)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)
        
        self.frames = {}
        
        # Initialize sub-frames
        from ui.admin_inventario import AdminInventario
        from ui.admin_usuarios import AdminUsuarios
        from ui.admin_config import AdminConfig
        from ui.admin_caja import AdminCaja
        from ui.admin_contabilidad import AdminContabilidad
        from ui.admin_informes import AdminInformes
        from ui.admin_inicio import AdminInicio
        
        self.frames["inventario"] = AdminInventario(self.main_container, self.db)
        self.frames["usuarios"] = AdminUsuarios(self.main_container, self.db)
        self.frames["config"] = AdminConfig(self.main_container, self.db)
        self.frames["caja"] = AdminCaja(self.main_container, self.db)
        self.frames["contabilidad"] = AdminContabilidad(self.main_container, self.db)
        self.frames["informes"] = AdminInformes(self.main_container, self.db)
        self.frames["inicio"] = AdminInicio(self.main_container, self.db)
        
        self.current_frame = None
        self.select_frame("inicio")

    def select_frame(self, name):
        if self.current_frame:
            self.current_frame.grid_forget()
            
        frame = self.frames.get(name)
        if frame:
            frame.grid(row=0, column=0, sticky="nsew")
            self.current_frame = frame
            
            # Refresh models when switching to views
            if name == "inventario":
                frame.cargar_productos()
            elif name == "usuarios":
                frame.cargar_usuarios()
            elif name == "caja":
                frame.cargar_datos()
            elif name == "contabilidad":
                frame.cargar_datos()
            elif name == "inicio":
                frame.cargar_resumen()

    def abrir_terminal(self):
        from ui.dashboard_cajero import DashboardCajero
        # Abrimos el POS por encima del Admin sin logout
        pos = DashboardCajero(self, self.db, self.user_nombre, self.user_id, is_subwindow=True)
        pos.grab_set()

    def cerrar_sesion(self):
        self.logout_callback(self)
        
