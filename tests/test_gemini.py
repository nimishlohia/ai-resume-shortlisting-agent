from src.services.llm_service import GeminiService

def main():
    llm = GeminiService()

    response = llm.generate(
        "Say hello in valid JSON format only."
    )

    print("\nGemini Response:\n")
    print(response)

if __name__ == "__main__":
    main()