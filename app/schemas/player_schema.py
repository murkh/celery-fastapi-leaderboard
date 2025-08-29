from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PlayerBase(BaseModel):
    """Base player schema."""
    username: str = Field(..., min_length=3, max_length=50, description="Player username")
    email: str = Field(..., description="Player email address")


class PlayerCreate(PlayerBase):
    """Schema for creating a new player."""
    pass


class PlayerUpdate(BaseModel):
    """Schema for updating player information."""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[str] = Field(None)


class PlayerStats(BaseModel):
    """Player statistics schema."""
    games_played: int = Field(default=0, ge=0, description="Total games played")
    games_won: int = Field(default=0, ge=0, description="Total games won")
    games_lost: int = Field(default=0, ge=0, description="Total games lost")
    win_ratio: float = Field(default=0.0, ge=0.0, le=1.0, description="Win ratio (0.0 to 1.0)")
    total_score: float = Field(default=0.0, description="Total accumulated score")
    average_score: float = Field(default=0.0, description="Average score per game")


class PlayerResponse(PlayerBase):
    """Schema for player response with stats."""
    id: str = Field(..., description="Player unique identifier")
    stats: PlayerStats = Field(..., description="Player statistics")
    created_at: datetime = Field(..., description="Player creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class GameResult(BaseModel):
    """Schema for game result."""
    player_id: str = Field(..., description="Player identifier")
    game_id: str = Field(..., description="Game identifier")
    score: float = Field(..., description="Game score")
    is_winner: bool = Field(..., description="Whether player won the game")
    game_duration: Optional[int] = Field(None, ge=0, description="Game duration in seconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Game timestamp")


class LeaderboardEntry(BaseModel):
    """Schema for leaderboard entry."""
    rank: int = Field(..., ge=1, description="Player rank in leaderboard")
    player_id: str = Field(..., description="Player identifier")
    username: str = Field(..., description="Player username")
    score: float = Field(..., description="Player score")
    games_played: int = Field(..., description="Total games played")
    win_ratio: float = Field(..., description="Win ratio")


class LeaderboardResponse(BaseModel):
    """Schema for leaderboard response."""
    entries: list[LeaderboardEntry] = Field(..., description="Leaderboard entries")
    total_players: int = Field(..., description="Total number of players")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of entries per page")
