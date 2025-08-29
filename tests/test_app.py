#!/usr/bin/env python3
"""
Test script to demonstrate the Game Leaderboard API functionality.
This script creates players, simulates games, and shows the leaderboard.
"""

import requests
import json
import time
from typing import List, Dict, Any

BASE_URL = "http://localhost:8000/api/v1"


def test_health_check():
    """Test the health check endpoint."""
    print("🔍 Testing health check...")
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running on localhost:8000")
        return False


def create_player(username: str, email: str) -> Dict[str, Any]:
    """Create a new player."""
    print(f"👤 Creating player: {username}")
    
    player_data = {
        "username": username,
        "email": email
    }
    
    response = requests.post(f"{BASE_URL}/players/", json=player_data)
    
    if response.status_code == 201:
        player = response.json()
        print(f"✅ Player created: {player['username']} (ID: {player['id']})")
        return player
    else:
        print(f"❌ Failed to create player: {response.status_code} - {response.text}")
        return None


def simulate_games(player_id: str, num_games: int = 3):
    """Simulate multiple games for a player."""
    print(f"🎮 Simulating {num_games} games for player {player_id}...")
    
    for i in range(num_games):
        print(f"  Game {i+1}/{num_games}...")
        
        response = requests.post(f"{BASE_URL}/players/{player_id}/simulate-game")
        
        if response.status_code == 200:
            result = response.json()
            game_result = result["game_result"]
            player_update = result["player_update"]
            
            print(f"    Score: {game_result['score']:.2f} → {game_result['final_score']:.2f}")
            print(f"    Winner: {game_result['is_winner']}")
            print(f"    New Rank: {player_update['new_rank']}")
        else:
            print(f"    ❌ Game simulation failed: {response.status_code}")
        
        time.sleep(0.5)  # Small delay between games


def get_leaderboard(page: int = 1, page_size: int = 10) -> Dict[str, Any]:
    """Get the leaderboard."""
    print(f"🏆 Getting leaderboard (page {page}, size {page_size})...")
    
    response = requests.get(f"{BASE_URL}/leaderboard/?page={page}&page_size={page_size}")
    
    if response.status_code == 200:
        leaderboard = response.json()
        print(f"✅ Leaderboard retrieved: {leaderboard['total_players']} total players")
        return leaderboard
    else:
        print(f"❌ Failed to get leaderboard: {response.status_code}")
        return None


def display_leaderboard(leaderboard: Dict[str, Any]):
    """Display the leaderboard in a nice format."""
    if not leaderboard or not leaderboard.get("entries"):
        print("📊 No leaderboard entries to display")
        return
    
    print("\n🏆 LEADERBOARD")
    print("=" * 80)
    print(f"{'Rank':<4} {'Username':<20} {'Score':<10} {'Games':<8} {'Win Ratio':<10}")
    print("-" * 80)
    
    for entry in leaderboard["entries"]:
        rank = entry["rank"]
        username = entry["username"]
        score = entry["score"]
        games = entry["games_played"]
        win_ratio = entry["win_ratio"]
        
        print(f"{rank:<4} {username:<20} {score:<10.2f} {games:<8} {win_ratio:<10.2%}")
    
    print("=" * 80)
    print(f"Page {leaderboard['page']} of {(leaderboard['total_players'] - 1) // leaderboard['page_size'] + 1}")
    print(f"Total Players: {leaderboard['total_players']}")


def get_player_stats(player_id: str) -> Dict[str, Any]:
    """Get player statistics."""
    print(f"📊 Getting stats for player {player_id}...")
    
    response = requests.get(f"{BASE_URL}/players/{player_id}")
    
    if response.status_code == 200:
        player = response.json()
        stats = player["stats"]
        
        print(f"✅ Player stats retrieved:")
        print(f"   Username: {player['username']}")
        print(f"   Games Played: {stats['games_played']}")
        print(f"   Games Won: {stats['games_won']}")
        print(f"   Games Lost: {stats['games_lost']}")
        print(f"   Win Ratio: {stats['win_ratio']:.2%}")
        print(f"   Total Score: {stats['total_score']:.2f}")
        print(f"   Average Score: {stats['average_score']:.2f}")
        
        return player
    else:
        print(f"❌ Failed to get player stats: {response.status_code}")
        return None


def main():
    """Main test function."""
    print("🚀 Starting Game Leaderboard API Test")
    print("=" * 50)
    
    # Test health check
    if not test_health_check():
        return
    
    print("\n" + "=" * 50)
    
    # Create players
    players = []
    
    player1 = create_player("alice_gamer", "alice@example.com")
    if player1:
        players.append(player1)
    
    player2 = create_player("bob_player", "bob@example.com")
    if player2:
        players.append(player2)
    
    player3 = create_player("charlie_winner", "charlie@example.com")
    if player3:
        players.append(player3)
    
    if not players:
        print("❌ No players created. Cannot continue with tests.")
        return
    
    print("\n" + "=" * 50)
    
    # Simulate games for each player
    for player in players:
        simulate_games(player["id"], num_games=5)
        print()
    
    print("=" * 50)
    
    # Get and display leaderboard
    leaderboard = get_leaderboard(page=1, page_size=10)
    if leaderboard:
        display_leaderboard(leaderboard)
    
    print("\n" + "=" * 50)
    
    # Show individual player stats
    for player in players:
        get_player_stats(player["id"])
        print()
    
    print("=" * 50)
    print("🎉 Test completed successfully!")
    print("\nYou can now:")
    print("1. Visit http://localhost:8000/docs for interactive API documentation")
    print("2. Use the API endpoints to create more players and simulate games")
    print("3. Monitor the leaderboard in real-time")


if __name__ == "__main__":
    main()
