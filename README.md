# Game Leaderboard API

A scalable game leaderboard application built with FastAPI, Celery, Redis using ZSET, and MongoDB for persistent storage.

## Features

- **Player Management**: Create, read, update, and delete players with persistent storage
- **Game Statistics**: Track games played, wins, losses, and win ratios
- **Redis ZSET Leaderboard**: Efficient leaderboard operations with automatic ranking
- **MongoDB Storage**: Async MongoDB operations for player data persistence
- **Celery Background Tasks**: Asynchronous game result processing
- **RESTful API**: Clean, documented API endpoints
- **Real-time Updates**: Immediate leaderboard updates after games

## Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   FastAPI   │    │   Celery    │    │    Redis    │    │   MongoDB   │
│   (Web)     │◄──►│  (Worker)   │◄──►│  (ZSET)    │◄──►│ (Storage)   │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Player    │    │   Game      │    │ Leaderboard│    │   Database  │
│   Service   │    │   Service   │    │   Service   │    │   Service   │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

## Tech Stack

- **Backend**: FastAPI (Python 3.12+) with async support
- **Database**: MongoDB with Motor (async driver)
- **Task Queue**: Celery with Redis broker
- **Leaderboard**: Redis ZSET for efficient ranking
- **API Documentation**: Auto-generated with FastAPI
- **Async Processing**: Celery workers for background tasks

## Prerequisites

- Python 3.12+
- Redis server
- MongoDB server
- Docker (optional, for Redis and MongoDB)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd celery-fastapi-leaderboard
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate.bat
   ```

3. **Install dependencies**
   ```bash
   uv add fastapi uvicorn pydantic pydantic-settings celery redis pymongo motor
   ```

4. **Start services with Docker**
   ```bash
   docker compose up -d
   ```

5. **Set environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

## Running the Application

1. **Start the FastAPI server**
   ```bash
   python main.py
   # Or
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Start Celery worker**
   ```bash
   celery -A app.core.celery_app worker --loglevel=info
   ```

3. **Start Celery beat (optional, for scheduled tasks)**
   ```bash
   celery -A app.core.celery_app beat --loglevel=info
   ```

## API Endpoints

### Players

- `POST /api/v1/players/` - Create a new player
- `GET /api/v1/players/{player_id}` - Get player by ID
- `GET /api/v1/players/username/{username}` - Get player by username
- `PUT /api/v1/players/{player_id}` - Update player information
- `DELETE /api/v1/players/{player_id}` - Delete a player
- `GET /api/v1/players/` - Get all players
- `GET /api/v1/players/{player_id}/rank` - Get player's leaderboard rank
- `POST /api/v1/players/{player_id}/simulate-game` - Simulate a game

### Leaderboard

- `GET /api/v1/leaderboard/` - Get leaderboard with pagination
- `GET /api/v1/leaderboard/top` - Get top players
- `GET /api/v1/leaderboard/stats` - Get game statistics
- `GET /api/v1/leaderboard/player/{player_id}/position` - Get player position
- `GET /api/v1/leaderboard/search` - Search players by rank range
- `DELETE /api/v1/leaderboard/clear` - Clear leaderboard (admin)

## Usage Examples

### 1. Create a Player

```bash
curl -X POST "http://localhost:8000/api/v1/players/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "gamer123",
    "email": "gamer@example.com"
  }'
```

### 2. Simulate a Game

```bash
curl -X POST "http://localhost:8000/api/v1/players/{player_id}/simulate-game"
```

### 3. Get Leaderboard

```bash
curl "http://localhost:8000/api/v1/leaderboard/?page=1&page_size=10"
```

### 4. Get Top Players

```bash
curl "http://localhost:8000/api/v1/leaderboard/top?limit=5"
```

## Database Schema

### Players Collection
```json
{
  "id": "uuid",
  "username": "string",
  "email": "string",
  "stats": {
    "games_played": 0,
    "games_won": 0,
    "games_lost": 0,
    "win_ratio": 0.0,
    "total_score": 0.0,
    "average_score": 0.0
  },
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Games Collection (Future Implementation)
```json
{
  "id": "uuid",
  "player_id": "uuid",
  "game_type": "string",
  "score": 0.0,
  "is_winner": false,
  "duration": 0,
  "timestamp": "datetime"
}
```

## Leaderboard Algorithm

The leaderboard uses Redis ZSET (Sorted Set) with the following scoring system:

1. **Base Score**: Raw game score
2. **Win Bonus**: 1.5x multiplier for winning
3. **Duration Bonus**: Up to 2x bonus for longer games
4. **Final Score**: Rounded to 2 decimal places

Scores are automatically sorted in descending order, providing efficient:
- Ranking queries
- Top-N player retrieval
- Range-based searches

## Celery Tasks

- `process_game_result` - Process game results asynchronously
- `update_leaderboard_score` - Update leaderboard scores
- `batch_update_leaderboard` - Batch update multiple scores
- `cleanup_inactive_players` - Clean up inactive players
- `generate_leaderboard_report` - Generate leaderboard reports

## Development

### Project Structure

```
celery-fastapi-leaderboard/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── player_routes.py
│   │       └── leaderboard_routes.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── redis_client.py
│   │   └── celery_app.py
│   ├── models/
│   │   └── player_model.py
│   ├── schemas/
│   │   └── player_schema.py
│   ├── services/
│   │   ├── player_service.py
│   │   └── game_service.py
│   ├── tasks/
│   │   └── game_tasks.py
│   └── main.py
├── docker-compose.yml
├── mongo-init.js
├── env.example
├── test_app.py
├── start.py
├── main.py
├── pyproject.toml
└── README.md
```

### Running Tests

```bash
uv add pytest pytest-asyncio httpx
pytest
```

### Code Quality

- Follows PEP 8 style guidelines
- Type hints throughout the codebase
- Comprehensive error handling
- Async/await patterns for I/O operations
- Proper database indexing for performance

## Production Considerations

1. **MongoDB**: Configure MongoDB clustering, authentication, and backup
2. **Redis**: Configure Redis persistence and clustering
3. **Celery**: Use multiple workers and configure monitoring
4. **Security**: Add authentication, rate limiting, and input validation
5. **Monitoring**: Add logging, metrics, and health checks
6. **Scaling**: Use load balancers and horizontal scaling

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For questions and support, please open an issue on GitHub.
