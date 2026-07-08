import os
import sys
from src import database, legal_bot, config

def run_tests():
    print("==================================================")
    print("         NYAYABOT LOCAL TEST RUNNER              ")
    print("==================================================")
    
    # 1. Check database connection and size
    try:
        collection = database.get_collection()
        count = collection.count()
        print(f"[SUCCESS] Connected to ChromaDB. Total indexed sections: {count}")
        if count == 0:
            print("[WARNING] Database is empty! Run 'src/database.py' to initialize.")
            return
    except Exception as e:
        print(f"[FAIL] Database connection failed: {e}")
        return
        
    # 2. Check Gemini API configuration
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        print("\n[SKIP] Gemini LLM test: GEMINI_API_KEY is not set in your .env file.")
        print("Please add your Google Gemini API Key to '.env' to test the full response generation.")
        print("\nTesting semantic search offline only...")
        run_offline_search_tests()
        return
    else:
        print("[SUCCESS] Gemini API Key detected.")
        
    # 3. Running End-to-End Tests (Search + Gemini RAG)
    test_cases = [
        {
            "name": "English Test: Theft of bicycle",
            "query": "Someone stole my bicycle from outside the store.",
            "lang": "English"
        },
        {
            "name": "Hindi Test: Mobile snatching",
            "query": "रास्ते में दो लोगों ने मुझसे मेरा मोबाइल फोन छीन लिया",
            "lang": "Hindi"
        },
        {
            "name": "Tamil Test: Assault",
            "query": "ஒரு நபர் என்னை வீதியில் அடித்து மிரட்டினார்",
            "lang": "Tamil"
        },
        {
            "name": "Marathi Test: Fraud/Cheating",
            "query": "एका माणसाने मला पैशांचे खोटे आश्वासन देऊन फसवले",
            "lang": "Marathi"
        }
    ]
    
    for case in test_cases:
        print(f"\n--------------------------------------------------")
        print(f"RUNNING: {case['name']}")
        print(f"Query: '{case['query']}'")
        print(f"--------------------------------------------------")
        
        # Step A: RAG retrieval
        hits = database.search_laws(case['query'], limit=2)
        print(f"-> ChromaDB matched {len(hits)} sections:")
        for h in hits:
            print(f"   * Section {h['section']}: {h['title']}")
            
        # Step B: Gemini Response Generation
        print("-> Querying Gemini API (1.5 Flash)...")
        response = legal_bot.generate_legal_response(case['query'], hits)
        print("\n--- AI Response ---")
        print(response)
        print("--------------------------------------------------")

def run_offline_search_tests():
    test_queries = [
        "stolen purse or bag",
        "physically attacked me and broke my arm",
        "house break-in during night",
        "fake documents and cheating money"
    ]
    
    for q in test_queries:
        hits = database.search_laws(q, limit=2)
        print(f"\nQuery: '{q}'")
        for h in hits:
            print(f"  -> Sec {h['section']} (dist: {h['distance']:.4f}): {h['title']}")

if __name__ == "__main__":
    run_tests()
