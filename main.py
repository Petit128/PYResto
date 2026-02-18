# main.py
import sys
import os
from PyQt5.QtWidgets import QApplication, QSplashScreen, QMessageBox
from PyQt5.QtGui import QFont, QPixmap, QColor
from PyQt5.QtCore import Qt, QTimer

# Créer les répertoires nécessaires
os.makedirs('database', exist_ok=True)
os.makedirs('icons', exist_ok=True)
os.makedirs('images/plats', exist_ok=True)
os.makedirs('reports/daily', exist_ok=True)
os.makedirs('reports/exports', exist_ok=True)

# Ajouter le chemin courant
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def show_splash_screen():
    """Affiche un écran de démarrage"""
    splash = QSplashScreen()
    
    # Créer un splash screen personnalisé
    splash_pix = QPixmap(400, 300)
    splash_pix.fill(QColor(52, 152, 219))  # Bleu
    
    # Ajouter du texte
    from PyQt5.QtGui import QPainter, QPen
    painter = QPainter(splash_pix)
    painter.setPen(QPen(Qt.white))
    painter.setFont(QFont("Arial", 20, QFont.Bold))
    painter.drawText(splash_pix.rect(), Qt.AlignCenter, "RU Réservation")
    painter.setFont(QFont("Arial", 12))
    painter.drawText(splash_pix.rect().adjusted(0, 40, 0, 0), Qt.AlignCenter, "Chargement...")
    painter.end()
    
    splash.setPixmap(splash_pix)
    splash.show()
    
    return splash

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("RU Réservation")
    app.setOrganizationName("Restaurant Universitaire")
    app.setFont(QFont("Arial", 10))
    
    # Afficher le splash screen
    splash = show_splash_screen()
    app.processEvents()
    
    try:
        from database.database import DatabaseManager
        from controllers.auth_controller import AuthController
        from views.login_dialog import LoginDialog
        
        print("=" * 60)
        print("🍽️  Démarrage de RU Réservation")
        print("=" * 60)
        
        # Simuler un chargement
        QTimer.singleShot(1500, lambda: splash.showMessage("Initialisation de la base de données...", 
                                                          Qt.AlignBottom | Qt.AlignCenter, Qt.white))
        app.processEvents()
        
        # Initialisation
        db_manager = DatabaseManager()
        
        QTimer.singleShot(1000, lambda: splash.showMessage("Chargement des contrôleurs...", 
                                                          Qt.AlignBottom | Qt.AlignCenter, Qt.white))
        app.processEvents()
        
        auth_controller = AuthController(db_manager)
        
        QTimer.singleShot(1000, lambda: splash.showMessage("Préparation de l'interface...", 
                                                          Qt.AlignBottom | Qt.AlignCenter, Qt.white))
        app.processEvents()
        
        # Fenêtre de connexion
        login_dialog = LoginDialog(auth_controller)
        
        def on_login_success(user_data):
            print(f"✅ Connexion réussie: {user_data['prenom']} {user_data['nom']}")
            print(f"   Type: {user_data['type_utilisateur']}")
            login_dialog.close()
            
            from views.main_window import MainWindow
            main_window = MainWindow(user_data, auth_controller)
            
            main_window.show()
            print("✅ Interface principale chargée")
            
            def on_logout(logout_data):
                print("🔒 Déconnexion")
                main_window.close()
                login_dialog.email_input.clear()
                login_dialog.password_input.clear()
                login_dialog.show()
            
            main_window.user_logged_out.connect(on_logout)
        
        login_dialog.login_successful.connect(on_login_success)
        
        # Fermer le splash screen et afficher la fenêtre de connexion
        splash.finish(login_dialog)
        login_dialog.show()
        
        print("✅ Application prête")
        print("=" * 60)
        print("\n📋 Fonctionnalités disponibles:")
        print("• Menu du jour avec photos des plats")
        print("• Système de panier et réservations")
        print("• Gestion complète des plats (CRUD)")
        print("• Dashboard admin avec statistiques")
        print("• Gestion des stocks avec alertes")
        print("• Export des réservations (CSV/PDF)")
        print("• Interface responsive")
        print("• Validation des données")
        print("=" * 60)
        
        sys.exit(app.exec_())
        
    except Exception as e:
        splash.close()
        import traceback
        traceback.print_exc()
        
        QMessageBox.critical(None, "Erreur", 
            f"Erreur lors du démarrage:\n{str(e)}\n\n"
            "Vérifiez que tous les fichiers sont présents.")
        
        sys.exit(1)

if __name__ == '__main__':
    main()