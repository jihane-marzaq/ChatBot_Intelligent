# test_jira_config.py
from jira_integration import jira_integration
import os
from dotenv import load_dotenv

load_dotenv()

def test_jira_config():
    print("🧪 Test de configuration Jira...")
    
    print(f"JIRA_SERVER: {os.getenv('JIRA_SERVER')}")
    print(f"JIRA_EMAIL: {os.getenv('JIRA_EMAIL')}")
    print(f"JIRA_PROJECT_KEY: {os.getenv('JIRA_PROJECT_KEY')}")
    print(f"JIRA_API_TOKEN: {'*' * len(os.getenv('JIRA_API_TOKEN', ''))}")
    
    # Tester la création d'un ticket de test
    test_ticket_data = {
        'ticket_id': 'TEST_001',
        'utilisateur_nom': 'Test User',
        'demande_texte': 'Problème de test pour vérifier l\'intégration Jira',
        'categorie_ia': 'problème réseau wifi internet connexion',
        'confidence_ia': 0.95,
        'urgence_ia': '⚠️ MOYENNE',
        'mots_cles': ['wifi', 'réseau'],
        'solutions_proposees': '1. Redémarrez le routeur\n2. Vérifiez les paramètres WiFi',
        'priorite': 'Normale'
    }
    
    print("\n🔄 Test de création de ticket Jira...")
    result = jira_integration.create_helpdesk_ticket(test_ticket_data)
    
    if result:
        print(f"✅ SUCCÈS! Ticket créé: {result['jira_key']}")
        print(f"🔗 URL: {result['jira_url']}")
    else:
        print("❌ Échec de la création du ticket")

if __name__ == "__main__":
    test_jira_config()