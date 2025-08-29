from datetime import datetime
from typing import Optional
from pymongo import MongoClient
from app.core.config import settings
import uuid


class PlayerModel:
    """Player model for MongoDB operations."""
    
    def __init__(self):
        # For simplicity, using a simple in-memory storage
        # In production, you'd connect to MongoDB
        self.players = {}
    
    def create_player(self, username: str, email: str) -> dict:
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
                "average_score": 0.0
            },
            "created_at": now,
            "updated_at": now
        }
        
        self.players[player_id] = player
        return player
    
    def get_player(self, player_id: str) -> Optional[dict]:
        """Get player by ID."""
        return self.players.get(player_id)
    
    def get_player_by_username(self, username: str) -> Optional[dict]:
        """Get player by username."""
        for player in self.players.values():
            if player["username"] == username:
                return player
        return None
    
    def update_player_stats(self, player_id: str, game_result: dict) -> Optional[dict]:
        """Update player statistics after a game."""
        if player_id not in self.players:
            return None
        
        player = self.players[player_id]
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
        player["updated_at"] = datetime.utcnow()
        
        return player
    
    def update_player_info(self, player_id: str, **kwargs) -> Optional[dict]:
        """Update player information."""
        if player_id not in self.players:
            return None
        
        player = self.players[player_id]
        
        for key, value in kwargs.items():
            if key in ["username", "email"]:
                player[key] = value
        
        player["updated_at"] = datetime.utcnow()
        return player
    
    def delete_player(self, player_id: str) -> bool:
        """Delete a player."""
        if player_id in self.players:
            del self.players[player_id]
            return True
        return False
    
    def get_all_players(self) -> list[dict]:
        """Get all players."""
        return list(self.players.values())


# Global instance
player_model = PlayerModel()
