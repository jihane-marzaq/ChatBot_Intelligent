# app.py CORRIGÉ
from chatbot_ai import helpdesk  # Import de l'instance existante
from database import db
import datetime

def main():
    print("🤖 Bienvenue sur le Chatbot HELPDESK Intelligent !")
    
    user_name = input("Entrez votre nom : ")
    email = input("Entrez votre adresse e-mail : ")

    while True:
        print("\n--- Nouveau Ticket ---")
        description = input("Décrivez votre problème : ")

        print("\nAnalyse en cours...")
        
        # Utiliser les méthodes de la classe HelpdeskIntelligent
        analyse = helpdesk.analyser_demande(description)
        solutions = helpdesk.get_solutions_intelligentes(analyse['categorie'], description)

        print(f"\n📂 Catégorie détectée : {analyse['categorie']}")
        print(f"🎯 Confiance : {analyse['confidence']:.0%}")
        print(f"🚨 Urgence : {analyse['urgence']}")
        print(f"💡 Réponse proposée : {solutions}")

        # Créer le ticket avec la méthode de la classe
        ticket_id = helpdesk.creer_ticket_bdd(user_name, description, analyse, solutions)
        
        if ticket_id:
            print(f"🎫 Ticket créé : {ticket_id}")

        continuer = input("\nSouhaitez-vous créer un autre ticket ? (o/n) : ").lower()
        if continuer != "o":
            print("\nMerci d'avoir utilisé le HELPDESK ! ✅")
            break

if __name__ == "__main__":
    main()