# -*- coding: utf-8 -*-
import os
import sys
import globalPluginHandler
import ui
import api
import wx

# --- CONFIGURACIÓN DE RUTAS ---
addon_dir = os.path.dirname(__file__)
lib_path = os.path.join(addon_dir, "lib")
if lib_path not in sys.path:
    sys.path.insert(0, lib_path)

try:
    import qrcode
    from PIL import Image
    ERROR_CARGA = None
except Exception as e:
    ERROR_CARGA = str(e)

class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    
    def script_generar_codigo_qr(self, gesture):
        if ERROR_CARGA:
            ui.message(f"Error de librerías: {ERROR_CARGA}")
            return

        # 1. Obtener datos del portapapeles
        try:
            texto = api.getClipData()
        except Exception:
            texto = None

        if not texto or not isinstance(texto, str) or not texto.strip():
            ui.message("El portapapeles está vacío.")
            return

        # 2. Llamar al diálogo usando wx.CallAfter para evitar bloqueos
        wx.CallAfter(self.ejecutar_flujo_guardado, texto)

    def ejecutar_flujo_guardado(self, texto):
        """Ejecuta el diálogo y la generación en el hilo de la UI."""
        parent = ui.mainFrame
        wildcard = "Imagen PNG (*.png)|*.png"
        
        dlg = wx.FileDialog(
            parent, 
            message="Elija dónde guardar el código QR",
            defaultDir=os.path.join(os.environ['USERPROFILE'], 'Desktop'),
            defaultFile="codigo_qr.png",
            wildcard=wildcard,
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT
        )
        
        if dlg.ShowModal() == wx.ID_OK:
            ruta_archivo = dlg.GetPath()
            dlg.Destroy()
            self.generar_y_guardar(texto, ruta_archivo)
        else:
            dlg.Destroy()
            ui.message("Operación cancelada.")

    def generar_y_guardar(self, texto, ruta):
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(texto)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(ruta)
            ui.message("QR guardado exitosamente.")
        except Exception as e:
            ui.message(f"Error al guardar: {str(e)}")

    __gestures = {
        "kb:control+shift+q": "generar_codigo_qr",
    }