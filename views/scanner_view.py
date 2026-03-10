from kivymd.uix.screen import MDScreen
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivymd.uix.dialog import MDDialog
from kivy.lang import Builder
from kivy.clock import Clock
import time

# We need to ensure kivy_garden.zbarcam is installed.
# If not available on desktop, this could crash, so we handle it gracefully if needed,
# but for the Android build it will be included.
try:
    from kivy_garden.zbarcam import ZBarCam
except ImportError:
    pass

Builder.load_string('''
<ScannerScreen>:
    name: "scanner"
    
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "Scanner QR"
            elevation: 4
            pos_hint: {"top": 1}
            
        ZBarCam:
            id: zbarcam
            on_symbols: root.on_symbols_detected(*args)
            
        MDLabel:
            id: status_label
            text: "Placez un code QR dans le cadre"
            halign: "center"
            size_hint_y: None
            height: "48dp"
            theme_text_color: "Secondary"
''')

class ScannerScreen(MDScreen):
    dialog = None
    last_scanned_data = None
    last_scan_time = 0

    def __init__(self, db_manager, system_services, **kwargs):
        super().__init__(**kwargs)
        self.db = db_manager
        self.sys_services = system_services

    def on_symbols_detected(self, instance, symbols):
        if not symbols:
            return
            
        # Get the first scanned symbol (QR Code)
        symbol = symbols[0]
        data = symbol.data.decode('utf-8')
        
        # Debounce: avoid processing the same QR code multiple times per second
        current_time = time.time()
        if data == self.last_scanned_data and (current_time - self.last_scan_time) < 3.0:
            return
            
        self.last_scanned_data = data
        self.last_scan_time = current_time
        
        # Pause camera parsing if possible, or just ignore next frames
        self.ids.status_label.text = "Code détecté !"
        self.sys_services.vibrate()
        
        # Save to database
        self.db.add_scan(data)
        
        # Show result dialog
        self.show_result_dialog(data)

    def show_result_dialog(self, data):
        if not self.dialog:
            is_url = data.startswith("http://") or data.startswith("https://")
            
            buttons = [
                MDFlatButton(
                    text="FERMER",
                    on_release=self.close_dialog
                ),
                MDRaisedButton(
                    text="COPIER",
                    on_release=lambda x: self.copy_data(data)
                ),
            ]
            
            if is_url:
                buttons.append(
                    MDRaisedButton(
                        text="OUVRIR LE LIEN",
                        md_bg_color=self.theme_cls.error_color, # Or primary, depends
                        on_release=lambda x: self.open_link(data)
                    )
                )

            self.dialog = MDDialog(
                title="Résultat du scan",
                text=data,
                buttons=buttons,
            )
        else:
            # Update existing dialog
            self.dialog.text = data
            
        self.dialog.open()

    def close_dialog(self, *args):
        if self.dialog:
            self.dialog.dismiss()
            self.ids.status_label.text = "Placez un code QR dans le cadre"

    def copy_data(self, data):
        self.sys_services.copy_to_clipboard(data)
        self.close_dialog()

    def open_link(self, url):
        self.sys_services.open_url(url)
        self.close_dialog()
