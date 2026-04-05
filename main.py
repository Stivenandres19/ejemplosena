import os
import ctypes
import customtkinter as ctk

# Fix blurriness on Windows (Applies DPI awareness)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

from database import Database

def main():
    # Establecer la apariencia visual por defecto
    ctk.set_appearance_mode("Dark")  
    ctk.set_default_color_theme("blue")  # Temas sugeridos: "blue" (default), "green", "dark-blue"

    # Iniciar conexión a DB y crear tablas si no existen
    db = Database()
    db.instalar_tablas()
    
    # Comprobar si hay configuración/usuario admin inicial
    db.inicializar_datos_por_defecto()
    
    # Usaremos la ventana de login como la raíz real (CTk) para mayor velocidad y menos bugs
    from ui.login import LoginWindow
    import ui.dashboard_admin as admin
    import ui.dashboard_cajero as cajero
    
    def on_login_success(user_id, user_nombre, user_rol, login_window):
        # Ocultar login en lugar de destruirlo
        login_window.withdraw()
        
        def logout_callback(app_instance):
            app_instance.destroy()
            # Restaurar la ventana de login
            login_window.deiconify()
            login_window.entry_password.delete(0, 'end')

        if user_rol == "Administrador":
            app = admin.DashboardAdmin(login_window, db, user_nombre, logout_callback, user_id)
        else:
            app = cajero.DashboardCajero(login_window, db, user_nombre, user_id, logout_callback)
            
    # Solo 1 instancia de ctk.CTk() es generada y es el Login.
    print("Iniciando aplicación. Preparando entorno Visual...")
    login_app = LoginWindow(db, on_login_success)
    login_app.mainloop()

if __name__ == "__main__":
    main()
