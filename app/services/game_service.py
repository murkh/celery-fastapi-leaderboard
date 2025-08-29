from typing import Optional, Dict, Any
from app.models.player_model import player_model
from app.core.redis_client import redis_client
from app.schemas.player_schema import GameResult
from app.core.celery_app import celery_app
import uuid
import random


class GameService:
    """Service layer for game operations and score calculations."""

    def calculate_score(self, game_result: GameResult) -> float:
        """Calculate the score for a game result."""
        base_score = game_result.score

        # Bonus for winning
        if game_result.is_winner:
            base_score *= 1.5

        # Bonus for game duration (longer games get more points)
        if game_result.game_duration:
            duration_bonus = min(game_result.game_duration / 60, 2.0)  # Max 2x bonus
            base_score *= 1 + duration_bonus * 0.1

        # Round to 2 decimal places
        return round(base_score, 2)

    def update_leaderboard_score(self, player_id: str, new_score: float) -> bool:
        """Update player's score in the leaderboard."""
        return redis_client.add_player_score(player_id, new_score)

    async def process_game_result(
        self, game_result: GameResult
    ) -> Optional[Dict[str, Any]]:
        """Process a game result and update player stats and leaderboard."""
        # Calculate the final score
        final_score = self.calculate_score(game_result)

        # Update player stats in the database
        updated_player = await player_model.update_player_stats(
            player_id=game_result.player_id,
            game_result={"is_winner": game_result.is_winner, "score": final_score},
        )

        if not updated_player:
            return None

        # Update leaderboard score
        success = self.update_leaderboard_score(game_result.player_id, final_score)

        if not success:
            return None

        # Return updated information
        return {
            "player_id": game_result.player_id,
            "final_score": final_score,
            "new_rank": redis_client.get_player_rank(game_result.player_id),
            "updated_stats": updated_player["stats"],
        }

    def simulate_game(self, player_id: str) -> Optional[GameResult]:
        """Simulate a game for testing purposes."""
        # Generate random game data
        is_winner = random.choice([True, False])
        base_score = random.uniform(10.0, 100.0)
        game_duration = random.randint(30, 300)  # 30 seconds to 5 minutes

        game_result = GameResult(
            player_id=player_id,
            game_id=str(uuid.uuid4()),
            score=base_score,
            is_winner=is_winner,
            game_duration=game_duration,
        )

        return game_result

    async def get_player_game_history(
        self, player_id: str, limit: int = 10
    ) -> list[GameResult]:
        """Get player's game history from MongoDB."""

        return []

    async def get_game_statistics(self) -> Dict[str, Any]:
        """Get overall game statistics."""
        total_players = redis_client.get_leaderboard_size()
        top_players = redis_client.get_top_players(5)

        if top_players:
            highest_score = top_players[0][1]
            average_score = sum(score for _, score in top_players) / len(top_players)
        else:
            highest_score = 0.0
            average_score = 0.0

        return {
            "total_players": total_players,
            "highest_score": highest_score,
            "average_score": round(average_score, 2),
            "top_5_players": [
                {"player_id": player_id, "score": score}
                for player_id, score in top_players
            ],
        }


# Global instance
game_service = GameService()


# Celery task for processing game results asynchronously
@celery_app.task
def process_game_result_async(game_result_data: dict) -> Optional[dict]:
    """Process game result asynchronously using Celery."""
    try:
        game_result = GameResult(**game_result_data)
        # Note: This is a sync wrapper around async code
        # In production, you might want to use asyncio.run() or similar
        import asyncio

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                game_service.process_game_result(game_result)
            )
            return result
        finally:
            loop.close()
    except Exception as e:
        print(f"Error processing game result: {e}")
        return None


# Celery task for updating leaderboard scores
@celery_app.task
def update_leaderboard_score_async(player_id: str, new_score: float) -> bool:
    """Update leaderboard score asynchronously."""
    try:
        return game_service.update_leaderboard_score(player_id, new_score)
    except Exception as e:
        print(f"Error updating leaderboard score: {e}")
        return False
