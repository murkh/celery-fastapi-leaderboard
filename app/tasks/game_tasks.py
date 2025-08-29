from celery import shared_task
from app.services.game_service import game_service
from app.schemas.player_schema import GameResult
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


@shared_task(name="process_game_result")
def process_game_result_task(game_result_data: dict) -> Optional[dict]:
    """Process game result asynchronously."""
    try:
        game_result = GameResult(**game_result_data)
        result = game_service.process_game_result(game_result)
        
        if result:
            logger.info(f"Successfully processed game result for player {result['player_id']}")
            return result
        else:
            logger.error(f"Failed to process game result for player {game_result.player_id}")
            return None
            
    except Exception as e:
        logger.error(f"Error processing game result: {e}")
        return None


@shared_task(name="update_leaderboard_score")
def update_leaderboard_score_task(player_id: str, new_score: float) -> bool:
    """Update leaderboard score asynchronously."""
    try:
        success = game_service.update_leaderboard_score(player_id, new_score)
        
        if success:
            logger.info(f"Successfully updated leaderboard score for player {player_id}")
        else:
            logger.error(f"Failed to update leaderboard score for player {player_id}")
            
        return success
        
    except Exception as e:
        logger.error(f"Error updating leaderboard score: {e}")
        return False


@shared_task(name="batch_update_leaderboard")
def batch_update_leaderboard_task(updates: list[dict]) -> dict:
    """Batch update multiple leaderboard scores."""
    results = {
        "successful": 0,
        "failed": 0,
        "errors": []
    }
    
    for update in updates:
        try:
            player_id = update.get("player_id")
            new_score = update.get("score")
            
            if not player_id or new_score is None:
                results["failed"] += 1
                results["errors"].append(f"Invalid update data: {update}")
                continue
            
            success = game_service.update_leaderboard_score(player_id, new_score)
            
            if success:
                results["successful"] += 1
            else:
                results["failed"] += 1
                
        except Exception as e:
            results["failed"] += 1
            results["errors"].append(f"Error processing update {update}: {e}")
    
    logger.info(f"Batch update completed: {results['successful']} successful, {results['failed']} failed")
    return results


@shared_task(name="cleanup_inactive_players")
def cleanup_inactive_players_task(days_inactive: int = 30) -> dict:
    """Clean up players who haven't played in a specified number of days."""
    # This is a placeholder for future implementation
    # In a real application, you would:
    # 1. Query players who haven't played in X days
    # 2. Remove them from the leaderboard
    # 3. Optionally archive their data
    
    logger.info(f"Cleanup task for players inactive for {days_inactive} days")
    
    return {
        "message": "Cleanup task completed",
        "players_removed": 0,
        "days_inactive": days_inactive
    }


@shared_task(name="generate_leaderboard_report")
def generate_leaderboard_report_task() -> dict:
    """Generate a comprehensive leaderboard report."""
    try:
        stats = game_service.get_game_statistics()
        
        report = {
            "timestamp": "2024-01-01T00:00:00Z",  # Placeholder
            "total_players": stats["total_players"],
            "highest_score": stats["highest_score"],
            "average_score": stats["average_score"],
            "top_players": stats["top_5_players"],
            "summary": f"Leaderboard contains {stats['total_players']} players with highest score of {stats['highest_score']}"
        }
        
        logger.info("Successfully generated leaderboard report")
        return report
        
    except Exception as e:
        logger.error(f"Error generating leaderboard report: {e}")
        return {"error": str(e)}
