# check_encoding.py
import os

def check_file_encoding():
    print("🔍 Vérification de l'encodage des fichiers...")
    
    if os.path.exists('.env'):
        print("1. Analyse du fichier .env...")
        with open('.env', 'rb') as f:
            content = f.read()
            print(f"   Taille: {len(content)} bytes")
            print(f"   Premiers bytes: {content[:100]}")
            
            # Essayer différents encodages
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            for encoding in encodings:
                try:
                    decoded = content.decode(encoding)
                    print(f"   ✅ Peut être décodé en: {encoding}")
                    print(f"      Contenu: {decoded[:100]}...")
                except:
                    print(f"   ❌ Ne peut pas être décodé en: {encoding}")
    else:
        print("❌ Fichier .env non trouvé")

if __name__ == "__main__":
    check_file_encoding()