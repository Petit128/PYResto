import csv
import json
from datetime import datetime
from PyQt5.QtWidgets import QFileDialog
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtGui import QTextDocument
import os

class ReportGenerator:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def export_reservations_csv(self, parent_widget, date=None):
        """Exporte les réservations en CSV"""
        file_path, _ = QFileDialog.getSaveFileName(
            parent_widget, "Exporter les réservations", 
            f"reservations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", 
            "CSV Files (*.csv)"
        )
        
        if not file_path:
            return False
        
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT 
                        r.id_reservation,
                        r.date_reservation,
                        r.heure_reservation,
                        u.nom,
                        u.prenom,
                        u.email,
                        u.telephone,
                        m.nom_menu,
                        r.statut,
                        r.total,
                        r.mode_consommation,
                        r.commentaire,
                        r.date_creation
                    FROM reservation r
                    JOIN utilisateur u ON r.id_utilisateur = u.id_utilisateur
                    JOIN menu m ON r.id_menu = m.id_menu
                    WHERE (? IS NULL OR r.date_reservation = ?)
                    ORDER BY r.date_reservation DESC, r.heure_reservation DESC
                """, (date, date))
                
                reservations = [dict(row) for row in cursor.fetchall()]
            
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                if reservations:
                    fieldnames = reservations[0].keys()
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
                    writer.writeheader()
                    writer.writerows(reservations)
            
            return True
            
        except Exception as e:
            print(f"Erreur export CSV: {e}")
            return False
    
    def export_reservations_pdf(self, parent_widget, date=None):
        """Exporte les réservations en PDF"""
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        
        file_path, _ = QFileDialog.getSaveFileName(
            parent_widget, "Exporter les réservations en PDF", 
            f"reservations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", 
            "PDF Files (*.pdf)"
        )
        
        if not file_path:
            return False
        
        try:
            # Récupérer les données
            with self.db.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT 
                        r.id_reservation,
                        r.date_reservation,
                        u.nom || ' ' || u.prenom as client,
                        m.nom_menu,
                        r.statut,
                        r.total,
                        r.date_creation
                    FROM reservation r
                    JOIN utilisateur u ON r.id_utilisateur = u.id_utilisateur
                    JOIN menu m ON r.id_menu = m.id_menu
                    WHERE (? IS NULL OR r.date_reservation = ?)
                    ORDER BY r.date_reservation DESC
                """, (date, date))
                
                data = cursor.fetchall()
            
            # Créer le PDF
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                spaceAfter=30
            )
            
            # Titre
            title = f"Rapport des réservations"
            if date:
                title += f" - {date}"
            elements.append(Paragraph(title, title_style))
            
            # Statistiques
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN statut = 'confirmee' THEN 1 ELSE 0 END) as confirmees,
                    SUM(CASE WHEN statut = 'annulee' THEN 1 ELSE 0 END) as annulees,
                    SUM(total) as chiffre_affaire
                FROM reservation 
                WHERE (? IS NULL OR date_reservation = ?)
            """, (date, date))
            
            stats = cursor.fetchone()
            
            stats_text = f"""
            <b>Statistiques:</b><br/>
            • Total réservations: {stats['total']}<br/>
            • Réservations confirmées: {stats['confirmees']}<br/>
            • Réservations annulées: {stats['annulees']}<br/>
            • Chiffre d'affaires: {stats['chiffre_affaire']:.2f} €<br/>
            """
            elements.append(Paragraph(stats_text, styles["Normal"]))
            elements.append(Spacer(1, 20))
            
            # Tableau des réservations
            if data:
                table_data = [['ID', 'Date', 'Client', 'Menu', 'Statut', 'Total']]
                
                for row in data:
                    table_data.append([
                        str(row['id_reservation']),
                        row['date_reservation'],
                        row['client'],
                        row['nom_menu'],
                        row['statut'].capitalize(),
                        f"{row['total']:.2f} €"
                    ])
                
                table = Table(table_data, colWidths=[0.5*inch, 0.8*inch, 1.5*inch, 1.5*inch, 0.8*inch, 0.8*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                ]))
                
                elements.append(table)
            
            # Pied de page
            elements.append(Spacer(1, 30))
            footer = Paragraph(
                f"Généré le {datetime.now().strftime('%d/%m/%Y %H:%M')} - Restaurant Universitaire",
                styles["Italic"]
            )
            elements.append(footer)
            
            # Générer le PDF
            doc.build(elements)
            return True
            
        except Exception as e:
            print(f"Erreur génération PDF: {e}")
            return False
    
    def generate_daily_report(self):
        """Génère un rapport quotidien automatique"""
        today = datetime.now().strftime('%Y-%m-%d')
        report_data = {}
        
        with self.db.get_connection() as conn:
            # Réservations du jour
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN statut = 'confirmee' THEN 1 ELSE 0 END) as confirmees,
                    SUM(CASE WHEN statut = 'annulee' THEN 1 ELSE 0 END) as annulees,
                    SUM(total) as chiffre_affaire,
                    AVG(total) as moyenne_ticket
                FROM reservation 
                WHERE date_reservation = ?
            """, (today,))
            report_data['reservations'] = dict(cursor.fetchone())
            
            # Plats les plus vendus
            cursor = conn.execute("""
                SELECT 
                    p.nom_plat,
                    SUM(rd.quantite) as quantite_vendue,
                    SUM(rd.total_ligne) as revenu
                FROM reservation_detail rd
                JOIN plat p ON rd.id_plat = p.id_plat
                JOIN reservation r ON rd.id_reservation = r.id_reservation
                WHERE r.date_reservation = ?
                GROUP BY p.id_plat
                ORDER BY quantite_vendue DESC
                LIMIT 5
            """, (today,))
            report_data['top_plats'] = [dict(row) for row in cursor.fetchall()]
            
            # Alertes stock
            cursor = conn.execute("""
                SELECT p.nom_plat, p.stock 
                FROM plat p
                WHERE p.stock < 10 AND p.statut = 'disponible'
                ORDER BY p.stock ASC
            """)
            report_data['stock_alerts'] = [dict(row) for row in cursor.fetchall()]
        
        # Sauvegarder le rapport
        os.makedirs('reports/daily', exist_ok=True)
        report_file = f'reports/daily/report_{today}.json'
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return report_data