# chatbot_ai.py - VERSION MODIFIÉE POUR API
print("DEBUG: chatbot_ai loading...")
from transformers import pipeline
print("DEBUG: transformers imported")
import datetime
import re
from database import db
print("DEBUG: db imported")
from jira_integration import jira_integration
print("DEBUG: jira imported")

class HelpdeskIntelligent:
    def __init__(self):
        print("Initialisation du système helpdesk intelligent...")
        
        # Modèle de classification uniquement
        try:
            print("⏳ Chargement du modèle IA (cela peut prendre quelques secondes)...")
            self.classifier = pipeline("zero-shot-classification", 
                                    model="facebook/bart-large-mnli")
            print("✅ Modèle IA chargé avec succès")
        except Exception as e:
            print(f"⚠️ ATTENTION: Impossible de charger le modèle IA: {e}")
            print("➡️ Passage en mode dégradé (mots-clés uniquement)")
            self.classifier = None
        
        # Catégories optimisées pour la détection
        self.categories = [
            "problème réseau wifi internet connexion",
            "problème matériel camera imprimante périphérique", 
            "problème logiciel application installation",
            "problème compte mot de passe authentification",
            "problème email messagerie communication",
            "autre problème technique"
        ]
        
        # Base de connaissances RICHE avec solutions détaillées
        self.base_solutions = {
            "problème réseau wifi internet connexion": {
                "solutions": [
                    "🔌 **Redémarrez votre routeur** : Débranchez l'alimentation 30 secondes, puis rebranchez",
                    "📱 **Vérifiez le WiFi sur l'appareil** : Activez/désactivez le mode avion, reconnectez-vous",
                    "💻 **Testez la connexion** : Branchez un câble Ethernet pour isoler le problème",
                    "⚙️ **Paramètres réseau** : Oubliez le réseau WiFi et ressaisissez le mot de passe",
                    "🔧 **DNS alternatif** : Essayez les DNS 8.8.8.8 (Google) ou 1.1.1.1 (Cloudflare)"
                ],
                "questions_suivi": [
                    "Le voyant du routeur est-il vert ?",
                    "D'autres appareils se connectent-ils au WiFi ?",
                    "Quel message d'erreur voyez-vous exactement ?"
                ]
            },
            "problème matériel camera imprimante périphérique": {
                "solutions": [
                    "🔌 **Vérifiez les connexions** : Câbles bien branchés, voyants allumés",
                    "🔄 **Redémarrage** : Éteignez/ralumez l'appareil et l'ordinateur",
                    "👨‍💻 **Pilotes** : Mettez à jour les pilotes dans Gestionnaire de périphériques",
                    "🔍 **Test différent** : Essayez l'appareil sur un autre port/ordinateur",
                    "🎯 **Permissions** : Vérifiez les autorisations d'accès à la caméra/micro"
                ],
                "questions_suivi": [
                    "L'appareil était-il fonctionnel avant ?",
                    "Des voyants sont-ils allumés ?",
                    "Un message d'erreur spécifique apparaît-il ?"
                ]
            },
            "problème logiciel application installation": {
                "solutions": [
                    "🔄 **Redémarrez l'application** : Fermez complètement et rouvrez",
                    "📥 **Mises à jour** : Vérifiez les mises à jour Windows/application",
                    "👨‍💼 **Mode admin** : Lancez le logiciel en tant qu'administrateur",
                    "🔧 **Réinstallation** : Désinstallez puis réinstallez le logiciel",
                    "💾 **Espace disque** : Vérifiez l'espace disponible sur le disque C:"
                ],
                "questions_suivi": [
                    "Quand le problème est-il apparu ?",
                    "L'application plante-t-elle ou ne s'ouvre pas ?",
                    "Avez-vous récemment installé des mises à jour ?"
                ]
            },
            "problème compte mot de passe authentification": {
                "solutions": [
                    "🔐 **Mot de passe oublié** : Utilisez la fonction de réinitialisation",
                    "👨‍💻 **Admin système** : Contactez votre administrateur pour débloquer le compte",
                    "⌨️ **Verrouillage** : Vérifiez que la touche CAPS LOCK n'est pas activée",
                    "📧 **Email de récupération** : Vérifiez vos emails (spam inclus)",
                    "⏰ **Synchronisation** : Vérifiez l'heure et date du système"
                ],
                "questions_suivi": [
                    "Quel message d'erreur voyez-vous à la connexion ?",
                    "Avez-vous accès à votre email de récupération ?",
                    "Le problème concerne-t-il un compte spécifique ?"
                ]
            }
        }
        
        self.tickets = {}
        print("✅ Système helpdesk intelligent initialisé !")
    
    def analyser_demande(self, texte):
        """Analyse la demande avec détection de mots-clés améliorée"""
        texte_lower = texte.lower().strip()
        
        # Détection manuelle des mots-clés pour améliorer la précision
        mots_cles_detectes = []
        if any(mot in texte_lower for mot in ['wifi', 'internet', 'connexion', 'réseau', 'connecter']):
            mots_cles_detectes.append('réseau')
        if any(mot in texte_lower for mot in ['camera', 'caméra', 'imprimante', 'clavier', 'souris', 'écran']):
            mots_cles_detectes.append('matériel')
        if any(mot in texte_lower for mot in ['mot de passe', 'compte', 'login', 'authentification']):
            mots_cles_detectes.append('compte')
        if any(mot in texte_lower for mot in ['logiciel', 'application', 'installer', 'mise à jour']):
            mots_cles_detectes.append('logiciel')
        
        # Classification avec le modèle
        if self.classifier:
            try:
                resultat = self.classifier(texte, candidate_labels=self.categories)
                categorie_modele = resultat["labels"][0]
                confidence = resultat["scores"][0]
            except Exception as e:
                print(f"⚠️ Erreur classification IA: {e}")
                categorie_modele = self.categories[-1] # Autre
                confidence = 0.0
        else:
            # Mode dégradé si pas de modèle
            categorie_modele = self.categories[-1] # Autre par défaut
            confidence = 0.5
            # Essayer de deviner avec les mots clés
            if mots_cles_detectes:
                if 'matériel' in mots_cles_detectes: categorie_modele = "problème matériel camera imprimante périphérique"
                elif 'réseau' in mots_cles_detectes: categorie_modele = "problème réseau wifi internet connexion"
                elif 'compte' in mots_cles_detectes: categorie_modele = "problème compte mot de passe authentification"
                elif 'logiciel' in mots_cles_detectes: categorie_modele = "problème logiciel application installation"
                confidence = 0.7
        
        # Fusion des résultats : priorité aux mots-clés si détection forte
        categorie_finale = categorie_modele
        if mots_cles_detectes:
            if 'matériel' in mots_cles_detectes and 'camera' in texte_lower:
                categorie_finale = "problème matériel camera imprimante périphérique"
                confidence = max(confidence, 0.8)
            elif 'réseau' in mots_cles_detectes and 'wifi' in texte_lower:
                categorie_finale = "problème réseau wifi internet connexion"
                confidence = max(confidence, 0.8)
        
        return {
            "categorie": categorie_finale,
            "confidence": confidence,
            "mots_cles": mots_cles_detectes,
            "urgence": self.detecter_urgence(texte_lower)
        }
    
    def detecter_urgence(self, texte):
        """Détecte le niveau d'urgence"""
        if any(mot in texte for mot in ["urgence", "urgent", "bloqué", "impossible", "panne", "critique"]):
            return "🚨 HAUTE"
        elif any(mot in texte for mot in ["problème", "souci", "ne fonctionne pas", "bug", "erreur"]):
            return "⚠️ MOYENNE"
        else:
            return "✅ BASSE"
    
    def get_solutions_intelligentes(self, categorie, demande):
        """Retourne des solutions pertinentes selon la catégorie"""
        if categorie in self.base_solutions:
            solutions_data = self.base_solutions[categorie]
            solutions = solutions_data["solutions"][:3]  # 3 premières solutions
            questions = solutions_data["questions_suivi"]
            
            # Personnaliser légèrement selon la demande
            texte_personnalise = f"**Pour votre problème :** '{demande}'\n\n"
            texte_personnalise += "**🎯 SOLUTIONS RECOMMANDÉES :**\n"
            
            for i, solution in enumerate(solutions, 1):
                texte_personnalise += f"\n{i}. {solution}"
            
            texte_personnalise += f"\n\n**🔍 POUR NOUS AIDER :**\n"
            for question in questions[:2]:
                texte_personnalise += f"• {question}\n"
            
            return texte_personnalise
        else:
            return self.get_solutions_generiques(demande)
    
    def get_solutions_generiques(self, demande):
        """Solutions pour catégories non spécifiques"""
        return f"""**Pour votre problème :** '{demande}'

**🎯 SOLUTIONS GÉNÉRIQUES :**

1. **🔄 Redémarrage complet** : Éteignez et rallumez votre équipement
2. **🔌 Vérification des connexions** : Câbles, alimentation, réseaux
3. **📞 Contact support** : Notre équipe peut vous aider au 01 23 45 67 89

**💡 Conseil :** Décrivez-nous plus précisément votre problème pour des solutions plus adaptées."""
    
    def creer_ticket_bdd(self, utilisateur, demande, analyse, solutions_proposees):
        """Crée un ticket dans la base de données PostgreSQL"""
        ticket_id = f"{datetime.datetime.now().strftime('%Y%m%d')}_{self.generer_numero_ticket()}"
        
        # Préparer les données pour la base de données
        ticket_data = {
            'ticket_id': ticket_id,
            'utilisateur_nom': utilisateur,
            'demande_texte': demande,
            'categorie_ia': analyse["categorie"],
            'confidence_ia': float(analyse['confidence']),
            'urgence_ia': analyse["urgence"],
            'mots_cles': analyse['mots_cles'],
            'solutions_proposees': solutions_proposees,
            'priorite': "Élevée" if "🚨" in analyse["urgence"] else "Normale"
        }
        
        # Enregistrer dans PostgreSQL
        if db.enregistrer_ticket(ticket_data):
            print(f"💾 Ticket enregistré dans la base de données: {ticket_id}")
            
            # Enregistrer aussi la conversation
            conversation_data = {
                'ticket_id': ticket_id,
                'message_utilisateur': demande,
                'reponse_ia': solutions_proposees,
                'categorie_predict': analyse["categorie"],
                'confidence_predict': float(analyse['confidence'])
            }
            db.enregistrer_conversation(conversation_data)
            
            # Créer le ticket Jira
            jira_result = jira_integration.create_helpdesk_ticket(ticket_data)
            if jira_result:
                # Enregistrer la synchronisation
                sync_data = {
                    'ticket_id': ticket_id,
                    'jira_key': jira_result['jira_key'],
                    'jira_url': jira_result['jira_url'],
                    'status': jira_result['status']
                }
                db.enregistrer_sync_jira(sync_data)
                print(f"🎫 Ticket Jira créé: {jira_result['jira_key']}")
                print(f"🔗 Lien Jira: {jira_result['jira_url']}")
            
            return ticket_id
        else:
            print("❌ Erreur lors de l'enregistrement du ticket")
            return None
        
    def generer_numero_ticket(self):
        """Génère un numéro de ticket unique"""
        return datetime.datetime.now().strftime('%H%M%S')
    
    def evaluer_satisfaction(self, ticket_id, note, probleme_resolu, commentaire=""):
        """Enregistre l'évaluation de satisfaction"""
        satisfaction_data = {
            'ticket_id': ticket_id,
            'satisfaction_note': note,
            'commentaire': commentaire,
            'probleme_resolu': probleme_resolu
        }
        if db.enregistrer_satisfaction(satisfaction_data):
            print("⭐ Évaluation enregistrée avec succès !")
            return True
        else:
            print("❌ Erreur enregistrement évaluation")
            return False

# ===================================================================
# INSTANCE GLOBALE (s'exécute à l'import mais sans interface console)
# ===================================================================
helpdesk = HelpdeskIntelligent()

# ===================================================================
# FONCTIONS UTILITAIRES POUR L'API
# ===================================================================
def classify_request(description):
    """Classe la requête en utilisant l'instance helpdesk."""
    analyse = helpdesk.analyser_demande(description)
    return analyse['categorie']

def generate_solution(description):
    """Génère une solution basée sur la description du problème."""
    analyse = helpdesk.analyser_demande(description)
    solution = helpdesk.get_solutions_intelligentes(analyse['categorie'], description)
    return solution

# ===================================================================
# FONCTIONS D'INTERFACE CONSOLE (optionnelles)
# ===================================================================
def afficher_analyse_complete(demande, analyse, solutions):
    """Affiche une analyse claire et professionnelle"""
    print(f"\n{'='*65}")
    print("🎯 **ANALYSE AUTOMATIQUE DU PROBLÈME**")
    print(f"{'='*65}")
    print(f"📝 **Demande** : {demande}")
    print(f"📂 **Catégorie** : {analyse['categorie'].replace('problème ', '').title()}")
    print(f"📊 **Confiance** : {analyse['confidence']:.0%}")
    print(f"🚨 **Niveau d'urgence** : {analyse['urgence']}")
    
    if analyse['mots_cles']:
        print(f"🔍 **Éléments détectés** : {', '.join(analyse['mots_cles'])}")
    
    print(f"\n{solutions}")
    print(f"\n{'='*65}")

def run_console_interface():
    """Fonction pour démarrer l'interface console (optionnel)"""
    print("\n🤖 **HELPDESK INTELLIGENT - SUPPORT TECHNIQUE**")
    print("=" * 65)
    print("💡 Décrivez votre problème en français pour des solutions immédiates")
    print("=" * 65)
    
    utilisateur = "Utilisateur"
    
    while True:
        try:
            demande = input("\n👩‍💻 **Décrivez votre problème technique** : ").strip()
            
            if demande.lower() in ['quit', 'exit', 'au revoir']:
                print("\n🤖 Merci d'avoir utilisé notre service helpdesk ! À bientôt 👋")
                break
                
            if demande.lower().startswith('statut jira '):
                jira_key = demande.split(' ')[2].upper()
                status = jira_integration.get_ticket_status(jira_key)
                if status:
                    print(f"\n📊 **STATUT JIRA {jira_key}**")
                    print(f"📝 Résumé: {status['summary']}")
                    print(f"🔄 Statut: {status['status']}")
                    print(f"👤 Assigné à: {status['assignee']}")
                    print(f"⏰ Dernière mise à jour: {status['updated']}")
                else:
                    print("❌ Ticket Jira non trouvé")
                continue
                
            if demande.lower() == 'mes tickets':
                if hasattr(helpdesk, 'tickets') and helpdesk.tickets:
                    print(f"\n📋 **VOS TICKETS ({len(helpdesk.tickets)})**")
                    for ticket_id, details in helpdesk.tickets.items():
                        print(f"   🎫 {ticket_id} : {details['demande'][:35]}... [{details['statut']}]")
                else:
                    print("📭 Aucun ticket ouvert.")
                continue
                    
            if demande.lower() in ['', ' ']:
                print("❌ Veuillez décrire votre problème.")
                continue

            print("\n🔄 **Analyse en cours...**")
            
            # 1. Analyse intelligente
            analyse = helpdesk.analyser_demande(demande)
            
            # 2. Génération de solutions adaptées
            solutions = helpdesk.get_solutions_intelligentes(analyse['categorie'], demande)
            
            # 3. Affichage des résultats
            afficher_analyse_complete(demande, analyse, solutions)
            
            print("\n💡 **Conseil** : Utilisez l'API pour intégrer avec votre frontend React")
            print("   POST http://localhost:5000/api/chat/analyze")
            print("   Content-Type: application/json")
            print('   {"message": "Votre problème ici"}')
            
        except KeyboardInterrupt:
            print("\n\n👋 **Session interrompue** - À bientôt !")
            break
        except Exception as e:
            print(f"\n❌ **Erreur technique** : {e}")
            print("🔄 Veuillez réessayer ou contacter le support.")

# ===================================================================
# POINT D'ENTRÉE (seulement si lancé directement)
# ===================================================================
if __name__ == '__main__':
    run_console_interface()