import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import shutil

class AdminConfig(ctk.CTkFrame):
    def __init__(self, master, db):
        super().__init__(master)
        self.db = db
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Container for centering
        container = ctk.CTkFrame(self)
        container.grid(row=0, column=0, padx=50, pady=50)
        
        self.lbl_title = ctk.CTkLabel(container, text="Parámetros del Sistema", font=ctk.CTkFont(size=24, weight="bold"))
        self.lbl_title.pack(pady=(20, 30))
        
        # Form
        ctk.CTkLabel(container, text="Nombre del Negocio").pack(anchor="w", padx=20)
        self.ent_nombre = ctk.CTkEntry(container, width=300)
        self.ent_nombre.pack(pady=(0, 15), padx=20)
        
        ctk.CTkLabel(container, text="NIT (Opcional)").pack(anchor="w", padx=20)
        self.ent_nit = ctk.CTkEntry(container, width=300)
        self.ent_nit.pack(pady=(0, 15), padx=20)
        
        ctk.CTkLabel(container, text="Tema de Color Principal").pack(anchor="w", padx=20)
        self.combo_tema = ctk.CTkComboBox(container, values=["blue", "green", "dark-blue"], width=300)
        self.combo_tema.pack(pady=(0, 15), padx=20)
        
        ctk.CTkLabel(container, text="Modo de Apariencia").pack(anchor="w", padx=20)
        self.combo_modo = ctk.CTkComboBox(container, values=["Dark", "Light"], width=300)
        self.combo_modo.pack(pady=(0, 15), padx=20)
        
        ctk.CTkLabel(container, text="Tamaño de Papel (Impresora)").pack(anchor="w", padx=20)
        self.combo_papel = ctk.CTkComboBox(container, values=["80 mm", "58 mm"], width=300)
        self.combo_papel.pack(pady=(0, 15), padx=20)
        
        # Logo config
        ctk.CTkLabel(container, text="Logo del Negocio").pack(anchor="w", padx=20)
        logo_frame = ctk.CTkFrame(container, fg_color="transparent")
        logo_frame.pack(pady=(0, 25), padx=20, fill="x")
        self.ent_logo = ctk.CTkEntry(logo_frame, width=200, state="disabled")
        self.ent_logo.pack(side="left", padx=(0, 10))
        btn_logo = ctk.CTkButton(logo_frame, text="Buscar...", width=80, command=self.seleccionar_logo)
        btn_logo.pack(side="left")
        
        self.btn_save = ctk.CTkButton(container, text="Guardar Cambios y Aplicar", height=40, font=ctk.CTkFont(weight="bold"), command=self.guardar_config)
        self.btn_save.pack(pady=(0, 20), padx=20, fill="x")
        
        self.cargar_datos()

    def cargar_datos(self):
        conf = self.db.fetch_one("SELECT nombre_negocio, nit, color_tema, modo_apariencia, tamaño_papel FROM configuracion")
        if conf:
            self.ent_nombre.delete(0, 'end')
            self.ent_nombre.insert(0, conf[0] if conf[0] else "")
            
            self.ent_nit.delete(0, 'end')
            self.ent_nit.insert(0, conf[1] if conf[1] else "")
            
            # Themes
            if conf[2]: self.combo_tema.set(conf[2])
            if conf[3]: self.combo_modo.set(conf[3])
            
            papel = f"{conf[4]} mm" if conf[4] else "80 mm"
            self.combo_papel.set(papel)
            
            # Additional column logic for logo if added recently
            try:
                logo_path = self.db.fetch_one("SELECT ruta_logo FROM configuracion")[0]
                if logo_path:
                    self.ent_logo.configure(state="normal")
                    self.ent_logo.delete(0, 'end')
                    self.ent_logo.insert(0, logo_path)
                    self.ent_logo.configure(state="disabled")
            except Exception:
                pass

    def seleccionar_logo(self):
        path = filedialog.askopenfilename(title="Seleccionar Logo", filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg;*.bmp")])
        if path:
            self.ent_logo.configure(state="normal")
            self.ent_logo.delete(0, 'end')
            self.ent_logo.insert(0, path)
            self.ent_logo.configure(state="disabled")

    def guardar_config(self):
        nombre = self.ent_nombre.get().strip()
        nit = self.ent_nit.get().strip()
        tema = self.combo_tema.get()
        modo = self.combo_modo.get()
        papel_str = self.combo_papel.get()
        papel_val = 80 if "80" in papel_str else 58
        logo_path = self.ent_logo.get()
        
        try:
            self.db.ejecutar_query(
                "UPDATE configuracion SET nombre_negocio=?, nit=?, color_tema=?, modo_apariencia=?, tamaño_papel=?, ruta_logo=?",
                (nombre, nit, tema, modo, papel_val, logo_path)
            )
            
            # Aplicar cambios instantáneos
            ctk.set_appearance_mode(modo)
            # CustomTkinter theme color changes usually require restart to catch everywhere cleanly, 
            # but we can try to set it dynamically.
            ctk.set_default_color_theme(tema)
            
            messagebox.showinfo("Configuración", "Dato guardado correctamente. Cambios de color principal tomarán efecto tras reiniciar.")
        except Exception as e:
            messagebox.showerror("Error", f"Fallo al guardar: {e}")
