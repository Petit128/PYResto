from datetime import datetime, timedelta

class ReservationModel:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def create_reservation(self, reservation_data):
        """Crée une nouvelle réservation"""
        with self.db.get_connection() as conn:
            try:
                conn.execute("BEGIN TRANSACTION")
                
                # Créer la réservation
                cursor = conn.execute("""
                    INSERT INTO reservation (id_utilisateur, id_menu, date_reservation, 
                                            heure_reservation, nombre_personnes, statut, 
                                            mode_consommation, commentaire)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    reservation_data['id_utilisateur'],
                    reservation_data['id_menu'],
                    reservation_data['date_reservation'],
                    reservation_data.get('heure_reservation'),
                    reservation_data.get('nombre_personnes', 1),
                    reservation_data.get('statut', 'en_attente'),
                    reservation_data.get('mode_consommation', 'sur_place'),
                    reservation_data.get('commentaire', '')
                ))
                reservation_id = cursor.lastrowid
                
                total = 0
                # Ajouter les plats
                for plat in reservation_data['plats']:
                    # Vérifier la disponibilité
                    cursor = conn.execute("""
                        SELECT quantite_max - quantite_reservee as disponible 
                        FROM menu_plat 
                        WHERE id_menu = ? AND id_plat = ?
                    """, (reservation_data['id_menu'], plat['id_plat']))
                    result = cursor.fetchone()
                    
                    if not result or result['disponible'] < plat['quantite']:
                        raise Exception(f"Plat {plat['id_plat']} non disponible")
                    
                    # Ajouter au détail
                    cursor = conn.execute("""
                        INSERT INTO reservation_detail (id_reservation, id_plat, quantite, prix_unitaire)
                        VALUES (?, ?, ?, ?)
                    """, (reservation_id, plat['id_plat'], plat['quantite'], plat['prix_unitaire']))
                    
                    # Mettre à jour le stock (optionnel, selon si on décrémente immédiatement)
                    if plat.get('decrement_stock', True):
                        plat_model = PlatModel(self.db)
                        plat_model.update_stock(plat['id_plat'], plat['quantite'], 'retrait', 
                                               f'Réservation #{reservation_id}')
                    
                    # Mettre à jour les quantités réservées dans le menu
                    conn.execute("""
                        UPDATE menu_plat 
                        SET quantite_reservee = quantite_reservee + ?
                        WHERE id_menu = ? AND id_plat = ?
                    """, (plat['quantite'], reservation_data['id_menu'], plat['id_plat']))
                    
                    total += plat['quantite'] * plat['prix_unitaire']
                
                # Mettre à jour le total
                conn.execute("UPDATE reservation SET total = ? WHERE id_reservation = ?", 
                           (total, reservation_id))
                
                conn.execute("COMMIT")
                return reservation_id
                
            except Exception as e:
                conn.execute("ROLLBACK")
                raise e
    

    def get_reservation_details(self, reservation_id):
        """Récupère les détails d'une réservation"""
        with self.db.get_connection() as conn:
            # Réservation
            cursor = conn.execute("""
                SELECT r.*, m.nom_menu, m.date_menu, m.type_service,
                       u.nom, u.prenom, u.email
                FROM reservation r
                JOIN menu m ON r.id_menu = m.id_menu
                JOIN utilisateur u ON r.id_utilisateur = u.id_utilisateur
                WHERE r.id_reservation = ?
            """, (reservation_id,))
            reservation = dict(cursor.fetchone())
            
            # Détails des plats
            cursor = conn.execute("""
                SELECT rd.*, p.nom_plat, p.description, p.image
                FROM reservation_detail rd
                JOIN plat p ON rd.id_plat = p.id_plat
                WHERE rd.id_reservation = ?
            """, (reservation_id,))
            reservation['plats'] = [dict(row) for row in cursor.fetchall()]
            
            return reservation
    

    def update_reservation_status(self, reservation_id, statut):
        """Met à jour le statut d'une réservation"""
        with self.db.get_connection() as conn:
            conn.execute("UPDATE reservation SET statut = ? WHERE id_reservation = ?", 
                       (statut, reservation_id))
            return True
    
    def cancel_reservation(self, reservation_id):
        """Annule une réservation et remet les stocks"""
        with self.db.get_connection() as conn:
            try:
                conn.execute("BEGIN TRANSACTION")
                
                # Récupérer les plats de la réservation
                cursor = conn.execute("""
                    SELECT rd.id_plat, rd.quantite, r.id_menu
                    FROM reservation_detail rd
                    JOIN reservation r ON rd.id_reservation = r.id_reservation
                    WHERE rd.id_reservation = ?
                """, (reservation_id,))
                plats = cursor.fetchall()
                
                # Remettre les stocks et quantités réservées
                for plat in plats:
                    # Remettre le stock
                    plat_model = PlatModel(self.db)
                    plat_model.update_stock(plat['id_plat'], plat['quantite'], 'ajout', 
                                           f'Annulation réservation #{reservation_id}')
                    
                    # Décrémenter les quantités réservées
                    conn.execute("""
                        UPDATE menu_plat 
                        SET quantite_reservee = quantite_reservee - ?
                        WHERE id_menu = ? AND id_plat = ?
                    """, (plat['quantite'], plat['id_menu'], plat['id_plat']))
                
                # Annuler la réservation
                conn.execute("UPDATE reservation SET statut = 'annulee' WHERE id_reservation = ?", 
                           (reservation_id,))
                
                conn.execute("COMMIT")
                return True
                
            except Exception as e:
                conn.execute("ROLLBACK")
                raise e

    def get_user_reservations(self, user_id, limit=10):
        """Récupère les réservations d'un utilisateur - TRI PAR DATE DÉCROISSANTE"""
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT r.*, m.nom_menu, m.date_menu, m.type_service,
                       COUNT(rd.id_detail) as nb_plats,
                       SUM(rd.total_ligne) as total_calcule
                FROM reservation r
                JOIN menu m ON r.id_menu = m.id_menu
                LEFT JOIN reservation_detail rd ON r.id_reservation = rd.id_reservation
                WHERE r.id_utilisateur = ?
                GROUP BY r.id_reservation
                ORDER BY r.date_reservation DESC, r.heure_reservation DESC, r.id_reservation DESC
                LIMIT ?
            """, (user_id, limit))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_all_reservations(self, date=None, statut=None): 
        """Récupère toutes les réservations - TRI PAR DATE DÉCROISSANTE"""
        with self.db.get_connection() as conn:
            query = """
                SELECT r.*, m.nom_menu, m.date_menu, m.type_service,
                       u.nom, u.prenom, u.email, u.telephone,
                       COUNT(rd.id_detail) as nb_plats,
                       SUM(rd.total_ligne) as total_calcule
                FROM reservation r
                JOIN menu m ON r.id_menu = m.id_menu
                JOIN utilisateur u ON r.id_utilisateur = u.id_utilisateur
                LEFT JOIN reservation_detail rd ON r.id_reservation = rd.id_reservation
                WHERE 1=1
            """
            params = []
            
            if date:
                query += " AND r.date_reservation = ?"
                params.append(date)
            
            if statut:
                query += " AND r.statut = ?"
                params.append(statut)
            
            # TRI EXPLICITE PAR DATE DÉCROISSANTE - ASSURER LE TRI
            query += """
                GROUP BY r.id_reservation
                ORDER BY r.date_reservation DESC, 
                         r.heure_reservation DESC, 
                         r.id_reservation DESC
            """
            
            cursor = conn.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            
            # Double vérification du tri
            if results:
                dates = [r['date_reservation'] for r in results]
                sorted_dates = sorted(dates, reverse=True)
                if dates != sorted_dates:
                    print("Retri manuel des réservations")
                    results.sort(key=lambda x: x['date_reservation'], reverse=True)
            
            return results

    def get_recent_reservations(self, days=7):
        """Récupère les réservations récentes des X derniers jours"""
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        with self.db.get_connection() as conn:
            cursor = conn.execute("""
                SELECT r.*, m.nom_menu, u.nom, u.prenom
                FROM reservation r
                JOIN menu m ON r.id_menu = m.id_menu
                JOIN utilisateur u ON r.id_utilisateur = u.id_utilisateur
                WHERE r.date_reservation >= ?
                ORDER BY r.date_reservation DESC, r.heure_reservation DESC
                LIMIT 50
            """, (start_date,))
            return [dict(row) for row in cursor.fetchall()]