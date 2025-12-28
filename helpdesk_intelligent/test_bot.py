# test_bdd_simple.py
import psycopg2
import os

def test_connection_simple():
    print("🧪 Test de connexion PostgreSQL...")
    
    # Test avec des paramètres directs (sans .env)
    config = {
        'host': 'localhost',
        'database': 'helpdesk_ai',
        'user': 'postgres', 
        'password': 'helpdesk123',  # Changez si nécessaire
        'port': '5432'
    }
    
    try:
        # Test 1: Connexion de base
        print("1. Test connexion de base...")
        conn = psycopg2.connect(**config)
        print("   ✅ Connexion réussie !")
        
        # Test 2: Vérifier la base
        print("2. Vérification base de données...")
        with conn.cursor() as cur:
            cur.execute("SELECT current_database();")
            db_name = cur.fetchone()[0]
            print(f"   ✅ Base connectée: {db_name}")
        
        # Test 3: Vérifier les tables
        print("3. Vérification tables...")
        with conn.cursor() as cur:
            cur.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            tables = cur.fetchall()
            print(f"   ✅ Tables trouvées: {len(tables)}")
            for table in tables:
                print(f"      - {table[0]}")
        
        conn.close()
        print("\n🎉 Tous les tests passés avec succès !")
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Erreur opérationnelle: {e}")
        print("\n🔍 Solutions possibles:")
        print("• PostgreSQL est-il démarré ?")
        print("• Le mot de passe est-il correct ?")
        print("• La base 'helpdesk_ai' existe-t-elle ?")
        return False
        
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
        return False

if __name__ == "__main__":
    test_connection_simple()