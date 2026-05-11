from src.agents.ranking_agent import RankingAgent

candidates = [
    {
        "candidate_name": "John Doe",
        "weighted_total": 8.5,
        "recommendation": "Hire"
    },
    {
        "candidate_name": "Alice Smith",
        "weighted_total": 7.2,
        "recommendation": "Consider"
    },
    {
        "candidate_name": "Bob Brown",
        "weighted_total": 6.1,
        "recommendation": "No Hire"
    }
]

agent = RankingAgent()

result = agent.rank_candidates(candidates)

print(result)