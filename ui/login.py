import customtkinter as ctk
from tkinter import messagebox
import os

class LoginWindow(ctk.CTk):
    def __init__(self, db, on_login_success):
        super().__init__()
        
        self.db = db
        self.on_login_success = on_login_success
        
        # Load configs
        config = self.db.fetch_one("SELECT nombre_negocio, color_tema, modo_apariencia FROM configuracion")
        if config:
            nombre_negocio, color_tema, modo_apariencia = config
            # Force Dark mode for a premium look
            ctk.set_appearance_mode("Dark")
            if color_tema: ctk.set_default_color_theme(color_tema)
        else:
            nombre_negocio = "Sistema POS"
            ctk.set_appearance_mode("Dark")
            
        self.title(f"{nombre_negocio} - Iniciar Sesión")
        self.geometry("800x550")
        self.resizable(False, False)
        
        # Grid layout for centering
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Beautiful centered card
        self.card = ctk.CTkFrame(self, width=400, corner_radius=20, fg_color=("gray90", "gray13"))
        self.card.grid(row=0, column=0, padx=20, pady=20)
        self.card.grid_columnconfigure(0, weight=1)
        
        # UI Elements
        from PIL import Image
        
        logo_img = None
        try:
            ruta_logo = self.db.fetch_one("SELECT ruta_logo FROM configuracion")[0]
            if ruta_logo and os.path.exists(ruta_logo):
                pil_img = Image.open(ruta_logo)
                # Max width/height for login
                pil_img.thumbnail((120, 120), Image.Resampling.LANCZOS)
                logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
        except Exception:
            pass

        if logo_img:
            self.lbl_logo = ctk.CTkLabel(self.card, text="", image=logo_img)
            self.lbl_logo.grid(row=0, column=0, pady=(40, 10))
            
        self.lbl_title = ctk.CTkLabel(self.card, text=nombre_negocio, font=ctk.CTkFont(family="Roboto", size=28, weight="bold"))
        self.lbl_title.grid(row=1, column=0, pady=(10 if logo_img else 40, 5))
        
        self.lbl_subtitle = ctk.CTkLabel(self.card, text="Acceso al Sistema", font=ctk.CTkFont(family="Roboto", size=14), text_color="gray60")
        self.lbl_subtitle.grid(row=2, column=0, pady=(0, 30))
        
        # Input Frame to constraint width nicely
        self.input_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.input_frame.grid(row=3, column=0, padx=40, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)
        
        self.entry_user = ctk.CTkEntry(self.input_frame, placeholder_text="👤 Usuario", height=45, font=ctk.CTkFont(size=14), corner_radius=10)
        self.entry_user.grid(row=0, column=0, pady=(0, 15), sticky="ew")
        
        self.entry_password = ctk.CTkEntry(self.input_frame, placeholder_text="🔒 Contraseña", show="*", height=45, font=ctk.CTkFont(size=14), corner_radius=10)
        self.entry_password.grid(row=1, column=0, pady=0, sticky="ew")
        
        self.btn_login = ctk.CTkButton(self.card, text="Entrar", height=45, font=ctk.CTkFont(size=15, weight="bold"), corner_radius=10, command=self.intentar_login)
        self.btn_login.grid(row=4, column=0, padx=40, pady=(30, 40), sticky="ew")
        
        # Bind enter key
        self.bind("<Return>", lambda e: self.intentar_login())
        
    def intentar_login(self):
        usr = self.entry_user.get()
        pwd = self.entry_password.get()
        
        if not usr or not pwd:
            messagebox.showwarning("Atención", "Por favor ingrese usuario y contraseña")
            return
            
        record = self.db.fetch_one("SELECT id, nombre, rol FROM usuarios WHERE usuario = ? AND password = ?", (usr, pwd))
        
        if record:
            user_id, user_nombre, user_rol = record
            self.on_login_success(user_id, user_nombre, user_rol, self)
        else:
            messagebox.showerror("Error", "Credenciales incorrectas")
