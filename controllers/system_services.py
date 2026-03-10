from plyer import clipboard, vibrator
from kivy.utils import platform
import webbrowser

class SystemServices:
    @staticmethod
    def copy_to_clipboard(text):
        """Copie le texte dans le presse-papiers du système."""
        try:
            clipboard.copy(text)
            return True
        except Exception as e:
            print(f"Erreur lors de la copie: {e}")
            return False

    @staticmethod
    def open_url(url):
        """Ouvre une URL dans le navigateur web par défaut."""
        try:
            webbrowser.open(url)
            return True
        except Exception as e:
            print(f"Erreur lors de l'ouverture de l'URL: {e}")
            return False

    @staticmethod
    def vibrate(duration=0.1):
        """Fait vibrer l'appareil (utile lors d'un scan réussi)."""
        try:
            if platform == 'android':
                vibrator.vibrate(time=duration)
        except Exception as e:
            print(f"Erreur lors de la vibration: {e}")

    @staticmethod
    def request_permissions():
        """Demande les permissions nécessaires sur Android (caméra)."""
        if platform == 'android':
            try:
                from android.permissions import request_permissions, Permission
                request_permissions([Permission.CAMERA, Permission.READ_EXTERNAL_STORAGE, Permission.WRITE_EXTERNAL_STORAGE])
            except Exception as e:
                print(f"Erreur de permission Android: {e}")
