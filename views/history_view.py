from kivymd.uix.screen import MDScreen
from kivymd.uix.list import MDList, TwoLineIconListItem, IconLeftWidget
from kivy.lang import Builder
from kivy.uix.scrollview import ScrollView

Builder.load_string('''
<HistoryScreen>:
    name: "history"
    
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "Historique des Scans"
            right_action_items: [["trash-can", lambda x: root.confirm_clear_history()]]
            elevation: 4
            
        ScrollView:
            MDList:
                id: history_list
                
        MDLabel:
            id: empty_label
            text: "Aucun scan dans l'historique"
            halign: "center"
            theme_text_color: "Hint"
            opacity: 1 if not root.has_items else 0
''')

class ScanHistoryItem(TwoLineIconListItem):
    def __init__(self, db_id, text, secondary_text, icon_name, on_delete=None, on_click=None, **kwargs):
        super().__init__(text=text, secondary_text=secondary_text, **kwargs)
        self.db_id = db_id
        
        # Add icon
        icon = IconLeftWidget(icon=icon_name)
        self.add_widget(icon)
        
        if on_click:
            self.on_release = lambda *args: on_click(self.text)

class HistoryScreen(MDScreen):
    has_items = False
    
    def __init__(self, db_manager, system_services, **kwargs):
        super().__init__(**kwargs)
        self.db = db_manager
        self.sys_services = system_services

    def on_pre_enter(self, *args):
        """Called right before the screen appears. Good time to refresh history."""
        self.refresh_history()

    def refresh_history(self):
        scans = self.db.get_all_scans()
        self.ids.history_list.clear_widgets()
        
        if scans:
            self.has_items = True
            self.ids.empty_label.opacity = 0
            for scan in scans:
                icon_name = "link" if scan["type"] == "URL" else "text"
                item = ScanHistoryItem(
                    db_id=scan["id"],
                    text=scan["content"],
                    secondary_text=scan["timestamp"],
                    icon_name=icon_name,
                    on_click=self.show_actions  # You can trigger the same dialog as in ScannerScreen
                )
                self.ids.history_list.add_widget(item)
        else:
            self.has_items = False
            self.ids.empty_label.opacity = 1

    def show_actions(self, content):
        # We can re-use the same dialog as the scanner, or just open URL directly if it's a URL.
        # For simplicity, we copy to clipboard and notify, and open if URL.
        
        # Quick action: Copy always
        self.sys_services.copy_to_clipboard(content)
        
        # Quick action: Open if URL
        is_url = content.startswith("http://") or content.startswith("https://")
        if is_url:
            self.sys_services.open_url(content)
            
        # Todo: can show a Snackbar "Copié !" instead of directly opening, but we keep it simple.

    def confirm_clear_history(self):
        # Ideally, a confirmation dialog here
        self.db.clear_history()
        self.refresh_history()
