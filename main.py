from kivymd.app import MDApp
from kivymd.uix.bottomnavigation import MDBottomNavigation, MDBottomNavigationItem
from kivy.lang import Builder
from kivy.core.window import Window

# Make sure window is somewhat mobile sized for desktop testing
Window.size = (360, 640)

# Import models and controllers
from models.database import DatabaseManager
from controllers.system_services import SystemServices

# Import views
from views.scanner_view import ScannerScreen
from views.history_view import HistoryScreen

class QRCodeScannerApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = DatabaseManager()
        self.sys = SystemServices()

    def build(self):
        # Set app colors
        self.theme_cls.primary_palette = "Teal"
        self.theme_cls.accent_palette = "Amber"
        self.theme_cls.theme_style = "Light" # or "Dark"

        # Request camera permissions on Android at startup
        self.sys.request_permissions()

        # Build Main Layout (Bottom Navigation holding our two screens)
        layout = MDBottomNavigation()

        # Scanner Tab
        scanner_item = MDBottomNavigationItem(
            name='screen 1',
            text='Scanner',
            icon='qrcode-scan'
        )
        self.scanner_screen = ScannerScreen(
            db_manager=self.db,
            system_services=self.sys
        )
        scanner_item.add_widget(self.scanner_screen)
        layout.add_widget(scanner_item)

        # History Tab
        history_item = MDBottomNavigationItem(
            name='screen 2',
            text='Historique',
            icon='history'
        )
        self.history_screen = HistoryScreen(
            db_manager=self.db,
            system_services=self.sys
        )
        history_item.add_widget(self.history_screen)
        layout.add_widget(history_item)

        return layout

if __name__ == "__main__":
    QRCodeScannerApp().run()
