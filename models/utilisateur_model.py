import hashlib
import json
from datetime import datetime

class UtilisateurModel:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def authentifier(self, email, mot_de_passe):
        """Authentifie un utilisateur"""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """SELECT * FROM utilisateur 
                   WHERE email = ? AND mot_de_passe = ? AND statut = 'actif'""",
                (email, hashlib.md5(mot_de_passe.encode()).hexdigest())
            )
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
    
    def creer_utilisateur(self, data):
        """Crée un nouvel utilisateur"""
        with self.db.get_connection() as conn:
            try:
                # Vérifier si l'email existe déjà
                cursor = conn.execute(
                    "SELECT COUNT(*) FROM utilisateur WHERE email = ?",
                    (data['email'],)
                )
                if cursor.fetchone()[0] > 0:
                    return {"success": False, "message": "Cet email est déjà utilisé"}
                
                # Vérifier si le matricule existe déjà
                cursor = conn.execute(
                    "SELECT COUNT(*) FROM utilisateur WHERE matricule = ?",
                    (data['matricule'],)
                )
                if cursor.fetchone()[0] > 0:
                    return {"success": False, "message": "Ce matricule existe déjà"}
                
                # Créer l'utilisateur
                cursor = conn.execute(
                    """INSERT INTO utilisateur 
                       (matricule, nom, prenom, email, telephone, mot_de_passe, 
                        formation, type_utilisateur)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        data['matricule'],
                        data['nom'],
                        data['prenom'],
                        data['email'],
                        data.get('telephone'),
                        hashlib.md5(data['mot_de_passe'].encode()).hexdigest(),
                        data.get('formation'),
                        data.get('type_utilisateur', 'etudiant'),
                    )
                )
                user_id = cursor.lastrowid
                
                return {
                    "success": True, 
                    "user_id": user_id,
                    "message": "Compte créé avec succès"
                }
                
            except Exception as e:
                return {"success": False, "message": f"Erreur: {str(e)}"}
    
    def obtenir_utilisateur_par_id(self, user_id):
        """Obtient un utilisateur par son ID"""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM utilisateur WHERE id_utilisateur = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def mettre_a_jour_profil(self, user_id, data):
        """Met à jour le profil d'un utilisateur"""
        with self.db.get_connection() as conn:
            conn.execute(
                """UPDATE utilisateur 
                   SET nom = ?, prenom = ?, email = ?, telephone = ?,
                       formation = ?,
                       date_modification = CURRENT_TIMESTAMP
                   WHERE id_utilisateur = ?""",
                (
                    data.get('nom'),
                    data.get('prenom'),
                    data.get('email'),
                    data.get('telephone'),
                    data.get('formation'),
                    user_id
                )
            )
            return True
    
    def changer_mot_de_passe(self, user_id, ancien_mdp, nouveau_mdp):
        """Change le mot de passe d'un utilisateur"""
        with self.db.get_connection() as conn:
            # Vérifier l'ancien mot de passe
            cursor = conn.execute(
                "SELECT mot_de_passe FROM utilisateur WHERE id_utilisateur = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            
            if not row or row[0] != hashlib.md5(ancien_mdp.encode()).hexdigest():
                return False
            
            # Mettre à jour le mot de passe
            conn.execute(
                """UPDATE utilisateur 
                   SET mot_de_passe = ?, date_modification = CURRENT_TIMESTAMP
                   WHERE id_utilisateur = ?""",
                (hashlib.md5(nouveau_mdp.encode()).hexdigest(), user_id)
            )
            return True
    
    def obtenir_statistiques_utilisateurs(self):
        """Obtient des statistiques sur les utilisateurs"""
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """SELECT 
                    type_utilisateur,
                    COUNT(*) as nombre,
                    SUM(CASE WHEN statut = 'actif' THEN 1 ELSE 0 END) as actifs,
                    SUM(CASE WHEN statut = 'inactif' THEN 1 ELSE 0 END) as inactifs
                   FROM utilisateur
                   GROUP BY type_utilisateur"""
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_all_users(self, user_type=None):
        """Récupère tous les utilisateurs"""
        with self.db.get_connection() as conn:
            query = "SELECT * FROM utilisateur WHERE 1=1"
            params = []
            
            if user_type:
                query += " AND type_utilisateur = ?"
                params.append(user_type)
            
            query += " ORDER BY nom, prenom"
            
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_user_stats(self):
        """Récupère les statistiques des utilisateurs"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    type_utilisateur,
                    COUNT(*) as total,
                    SUM(CASE WHEN statut = 'actif' THEN 1 ELSE 0 END) as actifs,
                    SUM(CASE WHEN statut = 'inactif' THEN 1 ELSE 0 END) as inactifs,
                    SUM(CASE WHEN statut = 'suspendu' THEN 1 ELSE 0 END) as suspendus
                FROM utilisateur
                GROUP BY type_utilisateur
            """)
            return [dict(row) for row in cursor.fetchall()]