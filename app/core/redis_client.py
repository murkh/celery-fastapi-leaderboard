import redis
from app.core.config import settings
from typing import List, Tuple, Optional


class RedisClient:
    """Redis client for leaderboard operations using ZSET."""

    def __init__(self):
        self.redis_client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=settings.redis_db,
            password=settings.redis_password,
            decode_responses=True,
        )
        self.leaderboard_key = settings.leaderboard_key

    def add_player_score(self, player_id: str, score: float) -> bool:
        """Add or update player score in the leaderboard."""
        try:
            return bool(
                self.redis_client.zadd(self.leaderboard_key, {player_id: score})
            )
        except Exception as e:
            print(f"Error adding player score: {e}")
            return False

    def get_player_rank(self, player_id: str) -> Optional[int]:
        """Get player's rank in the leaderboard (0-based, where 0 is the highest)."""
        try:
            rank = self.redis_client.zrevrank(self.leaderboard_key, player_id)
            return int(rank) + 1 if rank is not None else None
        except Exception as e:
            print(f"Error getting player rank: {e}")
            return None

    def get_player_score(self, player_id: str) -> Optional[float]:
        """Get player's current score."""
        try:
            score = self.redis_client.zscore(self.leaderboard_key, player_id)
            return float(score) if score is not None else None
        except Exception as e:
            print(f"Error getting player score: {e}")
            return None

    def get_top_players(self, limit: int = 10) -> List[Tuple[str, float]]:
        """Get top players from the leaderboard."""
        try:
            players = self.redis_client.zrevrange(
                self.leaderboard_key, 0, limit - 1, withscores=True
            )
            return [(player_id, float(score)) for player_id, score in players]
        except Exception as e:
            print(f"Error getting top players: {e}")
            return []

    def get_leaderboard_range(
        self, start: int = 0, end: int = -1
    ) -> List[Tuple[str, float]]:
        """Get players in a specific range from the leaderboard."""
        try:
            players = self.redis_client.zrevrange(
                self.leaderboard_key, start, end, withscores=True
            )
            return [(player_id, float(score)) for player_id, score in players]
        except Exception as e:
            print(f"Error getting leaderboard range: {e}")
            return []

    def remove_player(self, player_id: str) -> bool:
        """Remove player from the leaderboard."""
        try:
            return bool(self.redis_client.zrem(self.leaderboard_key, player_id))
        except Exception as e:
            print(f"Error removing player: {e}")
            return False

    def get_leaderboard_size(self) -> int:
        """Get total number of players in the leaderboard."""
        try:
            return self.redis_client.zcard(self.leaderboard_key)
        except Exception as e:
            print(f"Error getting leaderboard size: {e}")
            return 0

    def clear_leaderboard(self) -> bool:
        """Clear the entire leaderboard."""
        try:
            return bool(self.redis_client.delete(self.leaderboard_key))
        except Exception as e:
            print(f"Error clearing leaderboard: {e}")
            return False


redis_client = RedisClient()
