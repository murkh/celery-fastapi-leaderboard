from typing import List, Optional
from app.models.player_model import player_model
from app.core.redis_client import redis_client
from app.schemas.player_schema import (
    PlayerCreate,
    PlayerUpdate,
    PlayerResponse,
    LeaderboardEntry,
    LeaderboardResponse,
)


class PlayerService:
    """Service layer for player operations."""

    async def create_player(
        self, player_data: PlayerCreate
    ) -> Optional[PlayerResponse]:
        """Create a new player."""
        # Check if username already exists
        existing_player = await player_model.get_player_by_username(
            player_data.username
        )
        if existing_player:
            return None

        # Create player in database
        player = await player_model.create_player(
            username=player_data.username, email=player_data.email
        )

        # Add player to leaderboard with initial score
        redis_client.add_player_score(player["id"], 0.0)

        return PlayerResponse(**player)

    async def get_player(self, player_id: str) -> Optional[PlayerResponse]:
        """Get player by ID."""
        player = await player_model.get_player(player_id)
        if not player:
            return None

        return PlayerResponse(**player)

    async def get_player_by_username(self, username: str) -> Optional[PlayerResponse]:
        """Get player by username."""
        player = await player_model.get_player_by_username(username)
        if not player:
            return None

        return PlayerResponse(**player)

    async def update_player(
        self, player_id: str, player_data: PlayerUpdate
    ) -> Optional[PlayerResponse]:
        """Update player information."""
        # Check if username is being changed and if it already exists
        if player_data.username:
            existing_player = await player_model.get_player_by_username(
                player_data.username
            )
            if existing_player and existing_player["id"] != player_id:
                return None

        # Update player
        updated_player = await player_model.update_player_info(
            player_id, username=player_data.username, email=player_data.email
        )

        if not updated_player:
            return None

        return PlayerResponse(**updated_player)

    async def delete_player(self, player_id: str) -> bool:
        """Delete a player."""
        # Remove from leaderboard
        redis_client.remove_player(player_id)

        # Remove from database
        return await player_model.delete_player(player_id)

    async def get_leaderboard(
        self, page: int = 1, page_size: int = 10
    ) -> LeaderboardResponse:
        """Get leaderboard with pagination."""
        # Calculate start and end indices
        start = (page - 1) * page_size
        end = start + page_size - 1

        # Get leaderboard entries from Redis
        leaderboard_data = redis_client.get_leaderboard_range(start, end)

        # Get total player count
        total_players = redis_client.get_leaderboard_size()

        # Get player IDs from leaderboard
        player_ids = [player_id for player_id, _ in leaderboard_data]

        # Get player details from MongoDB
        players = await player_model.get_players_by_ids(player_ids)
        player_map = {player["id"]: player for player in players}

        # Build leaderboard entries
        entries = []
        for rank, (player_id, score) in enumerate(leaderboard_data, start + 1):
            player = player_map.get(player_id)
            if player:
                entry = LeaderboardEntry(
                    rank=rank,
                    player_id=player_id,
                    username=player["username"],
                    score=score,
                    games_played=player["stats"]["games_played"],
                    win_ratio=player["stats"]["win_ratio"],
                )
                entries.append(entry)

        return LeaderboardResponse(
            entries=entries, total_players=total_players, page=page, page_size=page_size
        )

    def get_player_rank(self, player_id: str) -> Optional[int]:
        """Get player's rank in the leaderboard."""
        return redis_client.get_player_rank(player_id)

    async def get_top_players(self, limit: int = 10) -> List[LeaderboardEntry]:
        """Get top players from the leaderboard."""
        leaderboard_data = redis_client.get_top_players(limit)

        # Get player IDs from leaderboard
        player_ids = [player_id for player_id, _ in leaderboard_data]

        # Get player details from MongoDB
        players = await player_model.get_players_by_ids(player_ids)
        player_map = {player["id"]: player for player in players}

        entries = []
        for rank, (player_id, score) in enumerate(leaderboard_data, 1):
            player = player_map.get(player_id)
            if player:
                entry = LeaderboardEntry(
                    rank=rank,
                    player_id=player_id,
                    username=player["username"],
                    score=score,
                    games_played=player["stats"]["games_played"],
                    win_ratio=player["stats"]["win_ratio"],
                )
                entries.append(entry)

        return entries

    async def get_all_players(self) -> List[PlayerResponse]:
        """Get all players."""
        players = await player_model.get_all_players()
        return [PlayerResponse(**player) for player in players]

    async def initialize_database(self):
        """Initialize database indexes."""
        await player_model.create_indexes()


# Global instance
player_service = PlayerService()
