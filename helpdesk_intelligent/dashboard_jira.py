# dashboard_jira.py
from database import db
from jira_integration import jira_integration
from datetime import datetime, timedelta
from psycopg2.extras import RealDictCursor

class JiraDashboard:
    def generate_sync_report(self):
        """Génère un rapport de synchronisation"""
        print("📊 TABLEAU DE BORD JIRA INTÉGRATION")
        print("=" * 60)
        
        # Statistiques de synchronisation
        with db.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_tickets,
                    COUNT(js.jira_key) as tickets_sync,
                    AVG(CASE WHEN js.jira_key IS NOT NULL THEN 1 ELSE 0 END) as taux_sync
                FROM tickets t
                LEFT JOIN jira_sync js ON t.ticket_id = js.ticket_id
            """)
            stats = cursor.fetchone()
            
            cursor.execute("""
                SELECT js.jira_status, COUNT(*) as count
                FROM jira_sync js
                GROUP BY js.jira_status
                ORDER BY count DESC
            """)
            status_stats = cursor.fetchall()
        
        print(f"• Tickets créés: {stats['total_tickets']}")
        print(f"• Tickets synchronisés Jira: {stats['tickets_sync']}")
        print(f"• Taux de synchronisation: {stats['taux_sync']:.1%}")
        
        print(f"\n📈 RÉPARTITION PAR STATUT JIRA:")
        for stat in status_stats:
            print(f"   {stat['jira_status']:20} : {stat['count']} tickets")
        
        # Tickets récents synchronisés
        print(f"\n🎫 TICKETS RÉCENTS SYNCHRONISÉS:")
        with db.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT t.ticket_id, t.demande_texte, js.jira_key, js.jira_status
                FROM tickets t
                JOIN jira_sync js ON t.ticket_id = js.ticket_id
                ORDER BY js.date_sync DESC
                LIMIT 5
            """)
            recent_tickets = cursor.fetchall()
            
            for ticket in recent_tickets:
                print(f"   {ticket['ticket_id']} → {ticket['jira_key']}")
                print(f"      {ticket['demande_texte'][:50]}...")
                print(f"      Statut: {ticket['jira_status']}")
                print()

if __name__ == "__main__":
    dashboard = JiraDashboard()
    dashboard.generate_sync_report()