import customtkinter as ctk
from tkinter import ttk, messagebox

class AdminUsuarios(ctk.CTkFrame):
    def __init__(self, master, db):
        super().__init__(master)
        self.db = db
        
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.lbl_title = ctk.CTkLabel(self, text="Gestión de Usuarios", font=ctk.CTkFont(size=24, weight="bold"))
        self.lbl_title.grid(row=0, column=0, pady=(20, 20), sticky="n")
        
        toolbar = ctk.CTkFrame(self)
        toolbar.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        
        self.btn_new_user = ctk.CTkButton(toolbar, text="Nuevo Usuario", command=self.modal_nuevo_usuario)
        self.btn_new_user.pack(side="left", padx=10, pady=10)
        
        self.btn_del_user = ctk.CTkButton(toolbar, text="Eliminar Seleccionado", fg_color="#c42b2b", hover_color="#911e1e", command=self.eliminar_usuario)
        self.btn_del_user.pack(side="left", padx=10, pady=10)
        
        style = ttk.Style()
        style.theme_use("default")
        
        self.tree = ttk.Treeview(self, columns=("ID", "Nombre", "Usuario", "Rol"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.column("ID", width=50, anchor="center")
        self.tree.heading("Nombre", text="Nombre")
        self.tree.heading("Usuario", text="Usuario")
        self.tree.heading("Rol", text="Rol")
        
        self.tree.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        self.cargar_usuarios()

    def cargar_usuarios(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        users = self.db.fetch_all("SELECT id, nombre, usuario, rol FROM usuarios")
        for u in users:
            self.tree.insert("", "end", values=u)

    def modal_nuevo_usuario(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Nuevo Usuario")
        modal.geometry("350x450")
        modal.grab_set()
        
        ctk.CTkLabel(modal, text="Nombre Completo").pack(pady=(10,0))
        ent_nom = ctk.CTkEntry(modal, width=250)
        ent_nom.pack(pady=5)
        
        ctk.CTkLabel(modal, text="Usuario (Login)").pack(pady=(10,0))
        ent_usr = ctk.CTkEntry(modal, width=250)
        ent_usr.pack(pady=5)
        
        ctk.CTkLabel(modal, text="Contraseña").pack(pady=(10,0))
        ent_pwd = ctk.CTkEntry(modal, width=250, show="*")
        ent_pwd.pack(pady=5)
        
        ctk.CTkLabel(modal, text="Rol").pack(pady=(10,0))
        combo_rol = ctk.CTkComboBox(modal, values=["Administrador", "Cajero"], width=250)
        combo_rol.pack(pady=5)
        
        def guardar():
            n = ent_nom.get().strip()
            u = ent_usr.get().strip()
            p = ent_pwd.get().strip()
            r = combo_rol.get()
            
            if not n or not u or not p:
                messagebox.showwarning("Faltan datos", "Debe llenar todos los campos")
                return
                
            try:
                self.db.ejecutar_query("INSERT INTO usuarios (nombre, usuario, password, rol) VALUES (?, ?, ?, ?)", (n, u, p, r))
                messagebox.showinfo("Éxito", "Usuario creado con éxito")
                self.cargar_usuarios()
                modal.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Verifique que el usuario no exista. Error: {e}")
                
        ctk.CTkButton(modal, text="Guardar", command=guardar).pack(pady=30)
        
    def eliminar_usuario(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Seleccione un usuario para eliminar")
            return
            
        item = self.tree.item(selected[0])
        user_id = item['values'][0]
        user_role = item['values'][3]
        
        if str(user_id) == "1" or user_role == "Administrador":
            messagebox.showerror("Bloqueo", "No se puede eliminar a un Administrador principal por seguridad.")
            return
            
        if messagebox.askyesno("Confirmar", f"¿Eliminar usuario '{item['values'][2]}'?"):
            try:
                self.db.ejecutar_query("DELETE FROM usuarios WHERE id = ?", (user_id,))
                self.cargar_usuarios()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar: {e}")
