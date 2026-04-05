import sqlite3
import os

class Database:
    def __init__(self, db_name="pos_bar.sqlite"):
        # Asegura la creación del archivo de la base local en la misma carpeta del script
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(base_dir, db_name)
    
    def connect(self):
        return sqlite3.connect(self.db_path)

    def ejecutar_query(self, query, parametros=()):
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, parametros)
            conn.commit()
            return cursor
            
    def fetch_all(self, query, parametros=()):
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, parametros)
            return cursor.fetchall()
            
    def fetch_one(self, query, parametros=()):
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, parametros)
            return cursor.fetchone()

    def instalar_tablas(self):
        tablas = [
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                usuario TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                rol TEXT NOT NULL -- 'Administrador' o 'Cajero'
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS configuracion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_negocio TEXT DEFAULT 'Mi Bar',
                nit TEXT DEFAULT '',
                color_tema TEXT DEFAULT 'blue',
                modo_apariencia TEXT DEFAULT 'Dark',
                ruta_logo TEXT DEFAULT '',
                tamaño_papel INTEGER DEFAULT 80 -- 58 u 80
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo_barras TEXT UNIQUE,
                nombre TEXT NOT NULL,
                id_categoria INTEGER,
                precio_compra REAL DEFAULT 0.0,
                precio_venta REAL NOT NULL,
                stock INTEGER DEFAULT 0,
                FOREIGN KEY (id_categoria) REFERENCES categorias(id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS ventas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
                id_usuario INTEGER,
                total REAL NOT NULL,
                FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS detalle_ventas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_venta INTEGER,
                id_producto INTEGER,
                cantidad INTEGER NOT NULL,
                precio_unitario REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (id_venta) REFERENCES ventas(id),
                FOREIGN KEY (id_producto) REFERENCES productos(id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS caja (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha_apertura DATETIME DEFAULT CURRENT_TIMESTAMP,
                fecha_cierre DATETIME,
                id_usuario INTEGER,
                monto_inicial REAL DEFAULT 0,
                monto_final REAL,
                monto_declarado REAL DEFAULT 0,
                descuadre REAL DEFAULT 0,
                estado TEXT DEFAULT 'ABIERTA' -- 'ABIERTA' o 'CERRADA'
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS mesas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                estado TEXT DEFAULT 'LIBRE' -- 'LIBRE' o 'OCUPADA'
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS pedidos_mesa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_mesa INTEGER NOT NULL,
                fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
                estado TEXT DEFAULT 'PENDIENTE', -- 'PENDIENTE' o 'PAGADO'
                FOREIGN KEY (id_mesa) REFERENCES mesas(id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS detalle_pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_pedido INTEGER NOT NULL,
                id_producto INTEGER NOT NULL,
                cantidad INTEGER NOT NULL,
                precio_unitario REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (id_pedido) REFERENCES pedidos_mesa(id),
                FOREIGN KEY (id_producto) REFERENCES productos(id)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS movimientos_extra (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL, -- 'INGRESO' o 'EGRESO'
                concepto TEXT NOT NULL,
                monto REAL NOT NULL,
                fecha DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]
        
        for tabla in tablas:
            self.ejecutar_query(tabla)
            
        try:
            self.ejecutar_query("ALTER TABLE caja ADD COLUMN id_usuario INTEGER")
        except Exception:
            pass
            
        try:
            self.ejecutar_query("ALTER TABLE caja ADD COLUMN monto_declarado REAL DEFAULT 0")
        except Exception:
            pass
            
        try:
            self.ejecutar_query("ALTER TABLE caja ADD COLUMN descuadre REAL DEFAULT 0")
        except Exception:
            pass
            
    def inicializar_datos_por_defecto(self):
        # Crear admin por defecto si no existe ninguno
        admin = self.fetch_one("SELECT id FROM usuarios WHERE rol = 'Administrador'")
        if not admin:
            # Clave temporal 'admin123'
            self.ejecutar_query("INSERT INTO usuarios (nombre, usuario, password, rol) VALUES (?, ?, ?, ?)",
                                ("Administrador Principal", "admin", "admin123", "Administrador"))
                                
        # Crear configuración base si no existe
        config = self.fetch_one("SELECT id FROM configuracion")
        if not config:
            self.ejecutar_query("INSERT INTO configuracion (nombre_negocio) VALUES ('Mi Bar y Licores')")
            
        # Inicializar mesas por defecto
        mesa = self.fetch_one("SELECT id FROM mesas")
        if not mesa:
            mesas_default = ["Barra", "Mesa 1", "Mesa 2", "Mesa 3", "Mesa 4", "Mesa 5", "Mesa 6"]
            for m in mesas_default:
                self.ejecutar_query("INSERT INTO mesas (nombre) VALUES (?)", (m,))
