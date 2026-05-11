from src.database.override_repository import OverrideRepository

repo = OverrideRepository()

repo.save_override(
    candidate_name="John Doe",
    original_score=8.5,
    updated_score=9.0,
    reason="Strong interview performance"
)

print(repo.get_overrides())