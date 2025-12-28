# database.py
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')



load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Établit la connexion à PostgreSQL"""
        try:
            self.connection = psycopg2.connect(
                host=os.getenv('DB_HOST'),
                database=os.getenv('DB_NAME'),
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASSWORD'),
                port=os.getenv('DB_PORT')
            )
            print("✅ Connexion a PostgreSQL reussie !")
        except Exception as e:
            print(f"❌ Erreur de connexion a la base de donnees: {e}")
    
    def create_tables(self):
        """Cree les tables si elles n'existent pas"""
        try:
            with self.connection.cursor() as cursor:
                
                # Table des tickets
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS tickets (
                        id SERIAL PRIMARY KEY,
                        ticket_id VARCHAR(20) UNIQUE NOT NULL,
                        utilisateur_nom VARCHAR(100) NOT NULL,
                        demande_texte TEXT NOT NULL,
                        categorie_ia VARCHAR(100) NOT NULL,
                        confidence_ia DECIMAL(5,4) NOT NULL,
                        urgence_ia VARCHAR(50) NOT NULL,
                        mots_cles TEXT,
                        solutions_proposees TEXT NOT NULL,
                        statut VARCHAR(50) DEFAULT 'Nouveau',
                        priorite VARCHAR(50) NOT NULL,
                        technicien VARCHAR(100) DEFAULT 'À assigner',
                        date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        date_modification TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Table des conversations
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS conversations (
                        id SERIAL PRIMARY KEY,
                        ticket_id VARCHAR(20) REFERENCES tickets(ticket_id),
                        message_utilisateur TEXT NOT NULL,
                        reponse_ia TEXT NOT NULL,
                        categorie_predict VARCHAR(100),
                        confidence_predict DECIMAL(5,4),
                        date_message TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Table de satisfaction
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS satisfaction (
                        id SERIAL PRIMARY KEY,
                        ticket_id VARCHAR(20) REFERENCES tickets(ticket_id),
                        satisfaction_note INTEGER CHECK (satisfaction_note >= 1 AND satisfaction_note <= 5),
                        commentaire TEXT,
                        probleme_resolu BOOLEAN,
                        date_evaluation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Ajoutez dans create_tables()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS jira_sync (
                    id SERIAL PRIMARY KEY,
                    ticket_id VARCHAR(20) REFERENCES tickets(ticket_id),
                    jira_key VARCHAR(50) UNIQUE NOT NULL,
                    jira_url TEXT NOT NULL,
                    jira_status VARCHAR(100) NOT NULL,
                    date_sync TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    date_last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")
                
                self.connection.commit()
                print("✅ Tables crees avec succes !")
                
        except Exception as e:
            print(f"❌ Erreur creation des tables: {e}")
    
    def enregistrer_ticket(self, ticket_data):
        """Enregistre un nouveau ticket dans la base"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO tickets 
                    (ticket_id, utilisateur_nom, demande_texte, categorie_ia, confidence_ia, 
                    urgence_ia, mots_cles, solutions_proposees, priorite)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    ticket_data['ticket_id'],
                    ticket_data['utilisateur_nom'],
                    ticket_data['demande_texte'],
                    ticket_data['categorie_ia'],
                    ticket_data['confidence_ia'],
                    ticket_data['urgence_ia'],
                    ', '.join(ticket_data['mots_cles']),
                    ticket_data['solutions_proposees'],
                    ticket_data['priorite']
                ))
                self.connection.commit()
                return True
        except Exception as e:
            print(f"❌ Erreur enregistrement ticket: {e}")
            return False
    
    def enregistrer_conversation(self, conversation_data):
        """Enregistre un message de conversation"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO conversations 
                    (ticket_id, message_utilisateur, reponse_ia, categorie_predict, confidence_predict)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    conversation_data['ticket_id'],
                    conversation_data['message_utilisateur'],
                    conversation_data['reponse_ia'],
                    conversation_data['categorie_predict'],
                    conversation_data['confidence_predict']
                ))
                self.connection.commit()
                return True
        except Exception as e:
            print(f"❌ Erreur enregistrement conversation: {e}")
            return False
    
    def enregistrer_satisfaction(self, satisfaction_data):
        """Enregistre l'évaluation de satisfaction"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO satisfaction 
                    (ticket_id, satisfaction_note, commentaire, probleme_resolu)
                    VALUES (%s, %s, %s, %s)
                """, (
                    satisfaction_data['ticket_id'],
                    satisfaction_data['satisfaction_note'],
                    satisfaction_data.get('commentaire', ''),
                    satisfaction_data['probleme_resolu']
                ))
                self.connection.commit()
                return True
        except Exception as e:
            print(f"❌ Erreur enregistrement satisfaction: {e}")
            return False
    
    def obtenir_tickets_utilisateur(self, utilisateur_nom):
        """Recupere tous les tickets d'un utilisateur"""
        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT * FROM tickets 
                    WHERE utilisateur_nom = %s 
                    ORDER BY date_creation DESC
                """, (utilisateur_nom,))
                return cursor.fetchall()
        except Exception as e:
            print(f"❌ Erreur recuperation tickets: {e}")
            return []
    
    def obtenir_statistiques(self):
        """Recupere des statistiques basiques"""
        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("SELECT COUNT(*) as total_tickets FROM tickets")
                total_tickets = cursor.fetchone()
                
                cursor.execute("SELECT COUNT(*) as tickets_resolus FROM tickets WHERE statut = 'Resolu'")
                tickets_resolus = cursor.fetchone()
                
                return {
                    'total_tickets': total_tickets['total_tickets'],
                    'tickets_resolus': tickets_resolus['tickets_resolus']
                }
        except Exception as e:
            print(f"❌ Erreur recuperation statistiques: {e}")
            return {}
        
    def enregistrer_sync_jira(self, sync_data):
        """Enregistre la synchronisation Jira"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                INSERT INTO jira_sync 
                (ticket_id, jira_key, jira_url, jira_status)
                VALUES (%s, %s, %s, %s)
            """, (
                sync_data['ticket_id'],
                sync_data['jira_key'],
                sync_data['jira_url'],
                sync_data['status']
            ))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"❌ Erreur enregistrement sync Jira: {e}")
        return False

    def obtenir_sync_jira(self, ticket_id):
        """Récupère les infos de sync Jira"""
        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                SELECT * FROM jira_sync WHERE ticket_id = %s
            """, (ticket_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"❌ Erreur récupération sync Jira: {e}")
        return None

# Instance globale de la base de données
db = DatabaseManager()