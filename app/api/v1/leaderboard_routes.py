from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from app.schemas.player_schema import LeaderboardResponse, LeaderboardEntry
from app.services.player_service import player_service
from app.services.game_service import game_service

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("/", response_model=LeaderboardResponse)
async def get_leaderboard(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Number of entries per page")
) -> LeaderboardResponse:
    """Get leaderboard with pagination."""
    return await player_service.get_leaderboard(page=page, page_size=page_size)


@router.get("/top", response_model=List[LeaderboardEntry])
async def get_top_players(
    limit: int = Query(10, ge=1, le=100, description="Number of top players to return")
) -> List[LeaderboardEntry]:
    """Get top players from the leaderboard."""
    return await player_service.get_top_players(limit=limit)


@router.get("/stats")
async def get_game_statistics() -> dict:
    """Get overall game statistics."""
    return await game_service.get_game_statistics()


@router.get("/player/{player_id}/position")
async def get_player_position(player_id: str) -> dict:
    """Get player's position and surrounding players in the leaderboard."""
    # Get player's rank
    rank = player_service.get_player_rank(player_id)
    if rank is None:
        raise HTTPException(status_code=404, detail="Player not found in leaderboard")
    
    # Get player info
    player = await player_service.get_player(player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    # Get surrounding players (5 above and 5 below)
    start = max(0, rank - 6)  # -6 because rank is 1-based
    end = rank + 4  # +4 to get 5 below (including current player)
    
    surrounding_players = await player_service.get_leaderboard(page=1, page_size=end-start+1)
    
    # Filter to get only the surrounding range
    surrounding_entries = []
    for entry in surrounding_players.entries:
        if start < entry.rank <= end:
            surrounding_entries.append(entry)
    
    return {
        "player": {
            "id": player_id,
            "username": player.username,
            "rank": rank,
            "score": player.stats.total_score,
            "stats": player.stats
        },
        "surrounding_players": surrounding_entries,
        "total_players": surrounding_players.total_players
    }


@router.get("/search")
async def search_players_by_rank_range(
    min_rank: int = Query(1, ge=1, description="Minimum rank"),
    max_rank: int = Query(100, ge=1, description="Maximum rank")
) -> dict:
    """Search players within a specific rank range."""
    if min_rank > max_rank:
        raise HTTPException(status_code=400, detail="min_rank must be less than or equal to max_rank")
    
    # Calculate page and page_size for the range
    range_size = max_rank - min_rank + 1
    page = (min_rank - 1) // 10 + 1
    page_size = min(range_size, 100)
    
    leaderboard = await player_service.get_leaderboard(page=page, page_size=page_size)
    
    # Filter entries within the specified range
    filtered_entries = [
        entry for entry in leaderboard.entries
        if min_rank <= entry.rank <= max_rank
    ]
    
    return {
        "entries": filtered_entries,
        "range": {"min_rank": min_rank, "max_rank": max_rank},
        "total_found": len(filtered_entries)
    }


@router.delete("/clear")
async def clear_leaderboard() -> dict:
    """Clear the entire leaderboard (admin function)."""
    from app.core.redis_client import redis_client
    
    success = redis_client.clear_leaderboard()
    if not success:
        raise HTTPException(status_code=500, detail="Failed to clear leaderboard")
    
    return {"message": "Leaderboard cleared successfully"}
