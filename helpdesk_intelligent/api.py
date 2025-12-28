# api.py - NOUVELLE API FLASK POUR VOTRE CODE EXISTANT
print("🚀 Starting API script execution...")
print("DEBUG: Importing Flask...")
from flask import Flask, request, jsonify, session
print("DEBUG: Importing CORS...")
from flask_cors import CORS
print("DEBUG: Importing helpdesk...")
from chatbot_ai import helpdesk  # Votre instance existante
print("DEBUG: Importing db...")
from database import db
print("DEBUG: Importing jira...")
from jira_integration import jira_integration
print("DEBUG: Imports done.")
import datetime
import uuid
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'helpdesk-secret-key-2024')
# Autoriser React (ports de développement courants)
CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3001"
        ],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# =============================================================================
# FONCTIONS UTILITAIRES
# =============================================================================

def generer_id_utilisateur():
    """Génère un ID utilisateur unique basé sur la session"""
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())
    return session['user_id']

def formater_reponse_api(analyse, solutions, ticket_id=None):
    """Formate la réponse de l'API de manière structurée"""
    return {
        'success': True,
        'data': {
            'analyse': {
                'categorie': analyse['categorie'],
                'confidence': float(analyse['confidence']),
                'urgence': analyse['urgence'],
                'mots_cles': analyse['mots_cles']
            },
            'solutions': solutions,
            'ticket_id': ticket_id,
            'timestamp': datetime.datetime.now().isoformat()
        }
    }

# =============================================================================
# ROUTES PRINCIPALES DE L'API
# =============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint de santé de l'API"""
    return jsonify({
        'status': 'healthy',
        'service': 'Helpdesk Intelligent API',
        'timestamp': datetime.datetime.now().isoformat(),
        'jira_connected': jira_integration.connected
    })

@app.route('/api/chat/analyze', methods=['POST'])
def analyser_demande():
    """
    🔍 Analyse une demande utilisateur et propose des solutions
    Corps attendu: {"message": "description du problème"}
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                'success': False,
                'error': 'Le champ "message" est requis'
            }), 400
        
        message = data['message'].strip()
        
        if not message:
            return jsonify({
                'success': False,
                'error': 'Le message ne peut pas être vide'
            }), 400
        
        print(f"🔍 Analyse de la demande: {message[:50]}...")
        
        # Utiliser VOTRE code existant pour l'analyse
        analyse = helpdesk.analyser_demande(message)
        solutions = helpdesk.get_solutions_intelligentes(analyse['categorie'], message)
        
        return jsonify(formater_reponse_api(analyse, solutions))
        
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse: {e}")
        return jsonify({
            'success': False,
            'error': f'Erreur lors de l\'analyse: {str(e)}'
        }), 500

@app.route('/api/tickets/create', methods=['POST'])
def creer_ticket():
    """
    🎫 Crée un ticket formel avec analyse IA
    Corps attendu: {
        "user_name": "Nom utilisateur",
        "email": "email@exemple.com", 
        "message": "description du problème"
    }
    """
    try:
        data = request.get_json()
        
        # Validation des champs requis
        required_fields = ['user_name', 'email', 'message']
        for field in required_fields:
            if field not in data or not data[field].strip():
                return jsonify({
                    'success': False,
                    'error': f'Le champ "{field}" est requis'
                }), 400
        
        user_name = data['user_name'].strip()
        email = data['email'].strip()
        message = data['message'].strip()
        
        print(f"🎫 Création ticket pour: {user_name} ({email})")
        
        # Utiliser VOTRE code existant pour l'analyse
        analyse = helpdesk.analyser_demande(message)
        solutions = helpdesk.get_solutions_intelligentes(analyse['categorie'], message)
        
        # Créer le ticket avec VOTRE méthode existante
        ticket_id = helpdesk.creer_ticket_bdd(user_name, message, analyse, solutions)
        
        if not ticket_id:
            return jsonify({
                'success': False,
                'error': 'Erreur lors de la création du ticket en base de données'
            }), 500
        
        response_data = formater_reponse_api(analyse, solutions, ticket_id)
        response_data['user'] = {
            'name': user_name,
            'email': email
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        print(f"❌ Erreur création ticket: {e}")
        return jsonify({
            'success': False,
            'error': f'Erreur lors de la création du ticket: {str(e)}'
        }), 500

@app.route('/api/tickets/<ticket_id>', methods=['GET'])
def get_ticket(ticket_id):
    """📋 Récupère les informations d'un ticket spécifique"""
    try:
        # Implémentez cette fonction dans votre database.py si nécessaire
        # Pour l'instant, retourne des informations basiques
        return jsonify({
            'success': True,
            'data': {
                'ticket_id': ticket_id,
                'status': 'En cours',
                'created_at': datetime.datetime.now().isoformat()
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 404

@app.route('/api/jira/status/<jira_key>', methods=['GET'])
def get_jira_status(jira_key):
    """📊 Récupère le statut d'un ticket Jira"""
    try:
        if not jira_integration.connected:
            return jsonify({
                'success': False,
                'error': 'Connexion Jira non disponible'
            }), 503
        
        status = jira_integration.get_ticket_status(jira_key)
        
        if status:
            return jsonify({
                'success': True,
                'data': status
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Ticket Jira non trouvé'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/satisfaction', methods=['POST'])
def evaluer_satisfaction():
    """
    ⭐ Enregistre une évaluation de satisfaction
    Corps attendu: {
        "ticket_id": "ID du ticket",
        "note": 5,
        "commentaire": "Commentaire optionnel"
    }
    """
    try:
        data = request.get_json()
        
        required_fields = ['ticket_id', 'note']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Le champ "{field}" est requis'
                }), 400
        
        ticket_id = data['ticket_id']
        note = data['note']
        commentaire = data.get('commentaire', '')
        
        # Utiliser VOTRE méthode existante
        success = helpdesk.evaluer_satisfaction(
            ticket_id, 
            note, 
            True,  # problème_resolu
            commentaire
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Évaluation enregistrée avec succès'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Erreur lors de l\'enregistrement de l\'évaluation'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# =============================================================================
# GESTION DES ERREURS
# =============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint non trouvé'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Erreur interne du serveur'
    }), 500

# =============================================================================
# POINT D'ENTRÉE
# =============================================================================

if __name__ == '__main__':
    print("🚀 Démarrage de l'API Helpdesk Intelligent...")
    print(f"🔗 URL: http://localhost:5001")
    print(f"📊 Santé: http://localhost:5001/api/health")
    print("=" * 50)
    app.run(
        host='127.0.0.1',
        port=5001,
        debug=True,
        threaded=True
    )