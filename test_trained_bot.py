from src.simple_trainer import TrainedBot

def test_bot():
    print("Testing Trained Security Bot")
    print("=" * 40)
    
    bot = TrainedBot()
    
    test_queries = [
        "scan network 192.168.1.1",
        "crack password admin123", 
        "vulnerability scan website",
        "analyze hash MD5",
        "enumerate services",
        "security best practices"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        response = bot.chat(query)
        print(f"Response: {response}")
        print("-" * 40)

if __name__ == "__main__":
    test_bot()