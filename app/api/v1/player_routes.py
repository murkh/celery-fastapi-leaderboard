from fastapi import APIRouter, HTTPException
from typing import List
from app.schemas.player_schema import (
    PlayerCreate,
    PlayerUpdate,
    PlayerResponse,
)
from app.services.player_service import player_service
from app.services.game_service import game_service

router = APIRouter(prefix="/players", tags=["players"])


@router.post("/", response_model=PlayerResponse, status_code=201)
async def create_player(player_data: PlayerCreate) -> PlayerResponse:
    """Create a new player."""
    player = await player_service.create_player(player_data)
    if not player:
        raise HTTPException(status_code=400, detail="Username already exists")
    return player


@router.get("/{player_id}", response_model=PlayerResponse)
async def get_player(player_id: str) -> PlayerResponse:
    """Get player by ID."""
    player = await player_service.get_player(player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@router.get("/username/{username}", response_model=PlayerResponse)
async def get_player_by_username(username: str) -> PlayerResponse:
    """Get player by username."""
    player = await player_service.get_player_by_username(username)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@router.put("/{player_id}", response_model=PlayerResponse)
async def update_player(player_id: str, player_data: PlayerUpdate) -> PlayerResponse:
    """Update player information."""
    player = await player_service.update_player(player_id, player_data)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@router.delete("/{player_id}", status_code=204)
async def delete_player(player_id: str) -> None:
    """Delete a player."""
    success = await player_service.delete_player(player_id)
    if not success:
        raise HTTPException(status_code=404, detail="Player not found")


@router.get("/", response_model=List[PlayerResponse])
async def get_all_players() -> List[PlayerResponse]:
    """Get all players."""
    return await player_service.get_all_players()


@router.get("/{player_id}/rank")
async def get_player_rank(player_id: str) -> dict:
    """Get player's rank in the leaderboard."""
    rank = player_service.get_player_rank(player_id)
    if rank is None:
        raise HTTPException(status_code=404, detail="Player not found in leaderboard")
    
    player = await player_service.get_player(player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    return {
        "player_id": player_id,
        "username": player.username,
        "rank": rank,
        "score": player.stats.total_score,
    }


@router.post("/{player_id}/simulate-game")
async def simulate_game(player_id: str) -> dict:
    """Simulate a game for the player (for testing purposes)."""
    # Check if player exists
    player = await player_service.get_player(player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    
    # Simulate game
    game_result = game_service.simulate_game(player_id)
    if not game_result:
        raise HTTPException(status_code=500, detail="Failed to simulate game")
    
    # Process game result
    result = await game_service.process_game_result(game_result)
    if not result:
        raise HTTPException(status_code=500, detail="Failed to process game result")
    
    return {
        "message": "Game simulated successfully",
        "game_result": {
            "game_id": game_result.game_id,
            "score": game_result.score,
            "final_score": result["final_score"],
            "is_winner": game_result.is_winner,
            "game_duration": game_result.game_duration,
        },
        "player_update": {
            "new_rank": result["new_rank"],
            "updated_stats": result["updated_stats"],
        },
    }
