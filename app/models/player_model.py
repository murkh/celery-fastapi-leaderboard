from datetime import datetime
from typing import Optional, List
from app.core.database import database
import uuid


class PlayerModel:
    """Player model for MongoDB operations using Motor for async operations."""

    def __init__(self):
        self.collection_name = "players"

    async def create_player(self, username: str, email: str) -> dict:
        """Create a new player."""
        player_id = str(uuid.uuid4())
        now = datetime.utcnow()

        player = {
            "id": player_id,
            "username": username,
            "email": email,
            "stats": {
                "games_played": 0,
                "games_won": 0,
                "games_lost": 0,
                "win_ratio": 0.0,
                "total_score": 0.0,
                "average_score": 0.0,
            },
            "created_at": now,
            "updated_at": now,
        }

        collection = database.get_collection(self.collection_name)
        await collection.insert_one(player)

        return player

    async def get_player(self, player_id: str) -> Optional[dict]:
        """Get player by ID."""
        collection = database.get_collection(self.collection_name)
        player = await collection.find_one({"id": player_id})
        return player

    async def get_player_by_username(self, username: str) -> Optional[dict]:
        """Get player by username."""
        collection = database.get_collection(self.collection_name)
        player = await collection.find_one({"username": username})
        return player

    async def update_player_stats(
        self, player_id: str, game_result: dict
    ) -> Optional[dict]:
        """Update player statistics after a game."""
        collection = database.get_collection(self.collection_name)

        # Get current player
        player = await collection.find_one({"id": player_id})
        if not player:
            return None

        stats = player["stats"]

        # Update basic stats
        stats["games_played"] += 1
        if game_result["is_winner"]:
            stats["games_won"] += 1
        else:
            stats["games_lost"] += 1

        # Calculate win ratio
        stats["win_ratio"] = stats["games_won"] / stats["games_played"]

        # Update score stats
        stats["total_score"] += game_result["score"]
        stats["average_score"] = stats["total_score"] / stats["games_played"]

        # Update timestamp
        update_data = {"$set": {"stats": stats, "updated_at": datetime.utcnow()}}

        result = await collection.update_one({"id": player_id}, update_data)

        if result.modified_count > 0:
            # Return updated player
            return await collection.find_one({"id": player_id})

        return None

    async def update_player_info(self, player_id: str, **kwargs) -> Optional[dict]:
        """Update player information."""
        collection = database.get_collection(self.collection_name)

        # Prepare update data
        update_data = {}
        for key, value in kwargs.items():
            if key in ["username", "email"] and value is not None:
                update_data[key] = value

        if not update_data:
            return None

        update_data["updated_at"] = datetime.utcnow()

        result = await collection.update_one({"id": player_id}, {"$set": update_data})

        if result.modified_count > 0:
            # Return updated player
            return await collection.find_one({"id": player_id})

        return None

    async def delete_player(self, player_id: str) -> bool:
        """Delete a player."""
        collection = database.get_collection(self.collection_name)
        result = await collection.delete_one({"id": player_id})
        return result.deleted_count > 0

    async def get_all_players(self) -> List[dict]:
        """Get all players."""
        collection = database.get_collection(self.collection_name)
        cursor = collection.find({})
        players = await cursor.to_list(length=None)
        return players

    async def get_players_by_ids(self, player_ids: List[str]) -> List[dict]:
        """Get multiple players by their IDs."""
        collection = database.get_collection(self.collection_name)
        cursor = collection.find({"id": {"$in": player_ids}})
        players = await cursor.to_list(length=None)
        return players

    async def create_indexes(self):
        """Create database indexes for better performance."""
        collection = database.get_collection(self.collection_name)

        await collection.create_index("username", unique=True)

        await collection.create_index("id")

        await collection.create_index("stats.total_score")
        await collection.create_index("stats.games_played")

        print("✅ Database indexes created successfully")


# Global instance
player_model = PlayerModel()
