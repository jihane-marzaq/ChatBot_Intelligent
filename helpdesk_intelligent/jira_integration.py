# jira_integration.py - VERSION FINALE SANS ERREUR CIRCULAIRE
from jira import JIRA
import os
from dotenv import load_dotenv

load_dotenv()

class JiraIntegration:
    def __init__(self):
        self.client = None
        self.connected = False
        self.connect()
    
    def connect(self):
        """Connexion à l'API Jira - Version résiliente"""
        try:
            # Vérifier si la configuration Jira existe
            jira_server = os.getenv('JIRA_SERVER')
            jira_email = os.getenv('JIRA_EMAIL')
            jira_token = os.getenv('JIRA_API_TOKEN')
            
            if not all([jira_server, jira_email, jira_token]):
                print("⚠️  Configuration Jira manquante dans .env - Mode hors ligne activé")
                self.connected = False
                return
            
            print("🔄 Tentative de connexion à Jira...")
            self.client = JIRA(
                server=jira_server,
                basic_auth=(jira_email, jira_token),
                timeout=10  # Timeout court pour éviter les blocages
            )
            
            # Test de connexion
            self.client.server_info()
            self.connected = True
            print("✅ Connexion Jira établie")
            
        except Exception as e:
            print(f"⚠️  Impossible de se connecter à Jira: {e}")
            print("🔧 Mode hors ligne activé - Les tickets seront créés uniquement en base locale")
            self.connected = False
            self.client = None
    
    def create_helpdesk_ticket(self, ticket_data):
        """Crée un ticket Jira à partir des données du chatbot - VERSION CORRIGÉE"""
        if not self.connected or not self.client:
            print("🔧 Mode hors ligne - Ticket enregistré localement seulement")
            return None
        
        try:
            # Mapping urgence → Priorité Jira
            priority_mapping = {
                "🚨 HAUTE": "Highest",
                "⚠️ MOYENNE": "High", 
                "✅ BASSE": "Medium"
            }
            
            priority = priority_mapping.get(ticket_data['urgence_ia'], "Medium")
            
            # Description riche avec analyse IA
            description = f"""
*Demande utilisateur:* {ticket_data['demande_texte']}

*Analyse IA:*
- Catégorie: {ticket_data['categorie_ia']} (Confiance: {ticket_data['confidence_ia']:.1%})
- Urgence: {ticket_data['urgence_ia']}
- Mots-clés: {ticket_data['mots_cles']}

*Solutions proposées par l'IA:*
{ticket_data['solutions_proposees']}

*Informations techniques:*
- Ticket ID: {ticket_data['ticket_id']}
- Utilisateur: {ticket_data['utilisateur_nom']}
""".strip()

            # Création du ticket Jira - VERSION CORRIGÉE sans components
            issue_dict = {
                'project': {'key': os.getenv('JIRA_PROJECT_KEY', 'SCRUM')},
                'summary': f"[HELPDESK] {ticket_data['demande_texte'][:100]}...",
                'description': description,
                'issuetype': {'name': 'Bug'},  # Essayez 'Task' si ça ne fonctionne pas
                'priority': {'name': priority},
                'labels': ['helpdesk-ai', 'auto-generated']
            }
            
            issue = self.client.create_issue(fields=issue_dict)
            
            print(f"🎫 Ticket Jira créé: {issue.key}")
            
            # Ajouter un commentaire avec les solutions IA
            comment = f"""
*Solutions IA recommandées:*
{ticket_data['solutions_proposees']}

_Ticket généré automatiquement par le système Helpdesk AI_
""".strip()
            
            self.client.add_comment(issue, comment)
            
            return {
                'jira_key': issue.key,
                'jira_url': f"{os.getenv('JIRA_SERVER')}/browse/{issue.key}",
                'status': issue.fields.status.name
            }
            
        except Exception as e:
            print(f"❌ Erreur création ticket Jira: {e}")
            
            # Tentative avec un type d'issue différent
            try:
                print("🔄 Tentative avec le type 'Task'...")
                issue_dict['issuetype'] = {'name': 'Task'}
                issue = self.client.create_issue(fields=issue_dict)
                
                print(f"🎫 Ticket Jira créé (Task): {issue.key}")
                
                return {
                    'jira_key': issue.key,
                    'jira_url': f"{os.getenv('JIRA_SERVER')}/browse/{issue.key}",
                    'status': issue.fields.status.name
                }
            except Exception as e2:
                print(f"❌ Échec avec 'Task' également: {e2}")
                return None
    
    def get_ticket_status(self, jira_key):
        """Récupère le statut d'un ticket Jira"""
        if not self.connected or not self.client:
            print("🔧 Mode hors ligne - Impossible de récupérer le statut Jira")
            return None
        
        try:
            issue = self.client.issue(jira_key)
            return {
                'status': issue.fields.status.name,
                'summary': issue.fields.summary,
                'assignee': getattr(issue.fields.assignee, 'displayName', 'Non assigné'),
                'updated': issue.fields.updated
            }
        except Exception as e:
            print(f"❌ Erreur récupération statut Jira: {e}")
            return None
    
    def get_available_issue_types(self):
        """Récupère les types d'issues disponibles"""
        if not self.connected:
            return []
        
        try:
            issue_types = self.client.issue_types()
            return [issue_type.name for issue_type in issue_types]
        except Exception as e:
            print(f"❌ Erreur récupération types d'issues: {e}")
            return []

# Instance globale - CORRECTION : pas d'import circulaire
jira_integration = JiraIntegration()