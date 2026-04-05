import os
import datetime

# Try to import win32print. If it fails, fallback to a print simulation.
try:
    import win32print
    import win32api
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False

class Printer:
    def __init__(self, db):
        self.db = db
        
    def set_default_printer(self, printer_name):
        if WIN32_AVAILABLE:
            win32print.SetDefaultPrinter(printer_name)

    def image_to_escpos(self, image_path, target_width=384):
        """Convierte una imagen en comandos raster GS v 0 para impresoras térmicas EPSON compatibles."""
        try:
            from PIL import Image
            if not os.path.exists(image_path):
                return b''
            img = Image.open(image_path)
            
            # Asegurar que el ancho es múltiplo de 8
            width = int(target_width)
            width = width - (width % 8)
            
            ratio = width / float(img.width)
            height = int((float(img.height) * float(ratio)))
            img = img.resize((width, height), Image.LANCZOS)
            
            # Convert to pure black and white (1-bit dithering o thresholding)
            # Para logos de recibos, un simple threshold negro es mejor.
            img = img.convert("L")
            img = img.point(lambda p: 255 if p > 128 else 0)
            img = img.convert("1")
            
            width_bytes = width // 8
            height_dots = height
            
            # Comando ESC/POS GS v 0
            # 1D 76 30 00 xL xH yL yH data...
            cmd = bytearray([0x1D, 0x76, 0x30, 0x00, 
                             width_bytes & 0xFF, (width_bytes >> 8) & 0xFF,
                             height_dots & 0xFF, (height_dots >> 8) & 0xFF])
                             
            pixels = img.load()
            for y in range(height_dots):
                for x_byte in range(width_bytes):
                    b = 0
                    for bit in range(8):
                        x = x_byte * 8 + bit
                        # Negro puro es pixel 0. Impresora requiere bit 1 para quemar.
                        if pixels[x, y] == 0:
                            b |= (1 << (7 - bit))
                    cmd.append(b)
                    
            cmd.extend(b'\x0A') # Linefeed extra despues de imagen
            return bytes(cmd)
        except Exception as e:
            print(f"Error parseando logo ESC/POS: {e}")
            return b''

    def print_ticket(self, user_name, cart_items, total, id_venta=None, mesa_nombre=""):
        config = self.db.fetch_one("SELECT nombre_negocio, nit, tamaño_papel, ruta_logo FROM configuracion")
        nombre_negocio = config[0] if config else "Mi Bar y Licores"
        nit = config[1] if config and config[1] else ""
        tamaño_papel = config[2] if config and config[2] else 80
        ruta_logo = config[3] if config and config[3] else ""
        
        # 80mm -> 48 cols, 384px logo. 58mm -> 32 cols, 200px logo.
        width = 48 if tamaño_papel == 80 else 32
        logo_px_width = 384 if tamaño_papel == 80 else 200
        
        # --- Construcción del Array de Textos ---
        lines = []
        
        # Header Center
        lines.append(nombre_negocio.upper().center(width))
        if nit: lines.append(f"NIT: {nit}".center(width))
        lines.append(" ")
        
        # Details Left
        lines.append(f"Factura Nro: #{id_venta if id_venta else 'S/N'}")
        lines.append(f"Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}")
        if mesa_nombre and mesa_nombre != "-":
            lines.append(f"Contexto: {mesa_nombre}")
        lines.append(f"Atiende: {user_name}")
        lines.append("-" * width)
        
        # Items Table Formatting
        lines.append("CANT PRODUCTO            P.UNIT   S.TOTAL")
        lines.append("-" * width)
        
        total_items = 0
        for item in cart_items:
            qty = str(item['qty'])
            total_items += int(qty)
            # Acortar nombre producto inteligente 
            name = item['nombre'][:18]
            
            # Formato de precios
            precio_u = f"${item['precio']:,.0f}"
            subt = f"${item['subtotal']:,.0f}"
            
            # Linea 1: Cantidad + Nombre
            line_1 = f"{qty.rjust(3)} {name.ljust(18)}"
            
            # Para alinear los precios a la derecha
            # La suma de qty+espacio+name ocupa 22 chars.
            # Quedan (width - 22) caracteres para precios. 
            espacio_central = width - len(line_1) - len(precio_u) - len(subt) - 2
            if espacio_central < 0: espacio_central = 1
            
            line_final = f"{line_1}{' '*espacio_central}{precio_u} {subt}"
            lines.append(line_final)
            
        lines.append("-" * width)
        
        # Resumen
        lines.append(f"Articulos: {total_items}")
        lines.append(f"TOTAL A PAGAR: ${total:,.2f}".rjust(width))
        lines.append(" ")
        lines.append(" ")
        lines.append("*** GRACIAS POR SU COMPRA ***".center(width))
        lines.append(" ".center(width))
        lines.append("\n\n\n\n") # Espacio para el corte
        
        ticket_str_final = "\n".join(lines)
        
        # --- Compilación de Payload de Impresión en Bytes ---
        payload = bytearray()
        
        # 0. Initialize printer \x1B\x40
        payload.extend(b'\x1B\x40')
        
        # 1. Image Centered (If applies)
        if ruta_logo and WIN32_AVAILABLE:
            payload.extend(b'\x1B\x61\x01') # Center alignment
            payload.extend(self.image_to_escpos(ruta_logo, target_width=logo_px_width))
            payload.extend(b'\x1B\x61\x00') # Back to Left alignment
            
        # 2. Text data
        payload.extend(ticket_str_final.encode('latin-1', errors='replace'))
        
        # 3. Cut command
        payload.extend(b'\x1D\x56\x41\x10')
        
        # --- Envio a Interfaz Windows ---
        if WIN32_AVAILABLE:
            try:
                printer_name = win32print.GetDefaultPrinter()
                hPrinter = win32print.OpenPrinter(printer_name)
                try:
                    hJob = win32print.StartDocPrinter(hPrinter, 1, (f"Ticket Venta #{id_venta}", None, "RAW"))
                    try:
                        win32print.StartPagePrinter(hPrinter)
                        win32print.WritePrinter(hPrinter, bytes(payload))
                        win32print.EndPagePrinter(hPrinter)
                    finally:
                        win32print.EndDocPrinter(hPrinter)
                finally:
                    win32print.ClosePrinter(hPrinter)
            except Exception as e:
                print(f"Error win32print RAW: {e}")
                self._print_to_file(ticket_str_final)
        else:
            self._print_to_file(ticket_str_final)
            
    def _print_to_file(self, content):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        test_path = os.path.join(base_dir, "..", "ticket_ultimo.txt")
        # Prepend a mock header if we are testing logo
        with open(test_path, "w", encoding="utf-8") as f:
            f.write("[-- LOGOTIPO POS IMAGEN --]\n")
            f.write(content)
        print(f"Ticket guardado simulado en {test_path}")
