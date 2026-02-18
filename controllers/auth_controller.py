from models.utilisateur_model import UtilisateurModel

class AuthController:
    def __init__(self, db_manager):
        self.user_model = UtilisateurModel(db_manager)
        self.db = db_manager
        self.current_user = None
    
    def authentifier(self, email, mot_de_passe):
        """Authentifie un utilisateur"""
        user = self.user_model.authentifier(email, mot_de_passe)
        if user:
            self.current_user = user
        return user
    
    def creer_utilisateur(self, user_data):
        """Crée un nouvel utilisateur"""
        return self.user_model.creer_utilisateur(user_data)
    
    def obtenir_utilisateur_courant(self):
        """Retourne l'utilisateur actuellement connecté"""
        return self.current_user
    
    def deconnecter(self):
        """Déconnecte l'utilisateur courant"""
        self.current_user = None
        return True
    
    def verifier_session(self):
        """Vérifie si une session est active"""
        return self.current_user is not None
    
    def has_permission(self, permission):
        """Vérifie si l'utilisateur a une permission spécifique"""
        if not self.current_user:
            return False
        
        user_type = self.current_user['type_utilisateur']
        
        # Définir les permissions par type d'utilisateur
        permissions = {
            'admin': ['view_all', 'edit_all', 'delete_all', 'manage_users', 'generate_reports'],
            'personnel': ['view_all', 'edit_limited', 'manage_reservations'],
            'etudiant': ['view_own', 'create_reservation', 'edit_own']
        }
        
        return permission in permissions.get(user_type, [])