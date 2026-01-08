"""
Washington Wizards 2026-27 Season Simulation
Full 82-game regular season + playoffs simulation

Assumptions:
- Wizards get #1 pick and draft AJ Dybantsa
- Starting lineup: Trae Young, Tre Johnson, Kyshawn George, Bilal Coulibaly, Alex Sarr
- Bench stays mostly the same with addition of Dybantsa
- CJ McCollum traded away (part of Trae Young deal)
"""

import random
import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Tuple
import json

random.seed(42)  # For reproducibility
np.random.seed(42)

@dataclass
class Player:
    name: str
    position: str
    age: int
    ppg: float
    rpg: float
    apg: float
    spg: float
    bpg: float
    fg_pct: float
    three_pct: float
    off_rating: float  # Individual offensive impact
    def_rating: float  # Individual defensive impact (lower is better)
    minutes: float
    is_starter: bool
    injury_prone: float  # 0-1 scale, higher = more injury risk

# 2026-27 Wizards Roster with projected stats
# Using current 2025-26 stats as baseline with year-over-year development

wizards_roster = [
    # STARTERS
    Player("Trae Young", "PG", 28, 25.5, 3.2, 10.5, 1.1, 0.1, 0.43, 0.35, 118, 122, 34, True, 0.15),
    Player("Tre Johnson", "SG", 20, 15.0, 3.0, 3.5, 1.0, 0.3, 0.44, 0.37, 110, 112, 30, True, 0.10),
    Player("Kyshawn George", "SF", 21, 16.5, 6.0, 5.5, 1.2, 1.0, 0.47, 0.38, 112, 110, 32, True, 0.12),
    Player("Bilal Coulibaly", "PF", 22, 13.0, 5.5, 3.5, 1.8, 1.2, 0.45, 0.32, 108, 106, 30, True, 0.18),
    Player("Alex Sarr", "C", 21, 19.5, 9.0, 3.0, 1.0, 2.8, 0.52, 0.33, 115, 105, 32, True, 0.12),
    
    # KEY BENCH - AJ Dybantsa as #1 pick rookie
    Player("AJ Dybantsa", "SF/PF", 19, 14.5, 5.5, 2.5, 1.0, 0.8, 0.44, 0.33, 110, 112, 26, False, 0.08),
    Player("Bub Carrington", "PG", 21, 10.0, 3.5, 5.0, 0.8, 0.2, 0.42, 0.36, 108, 113, 22, False, 0.10),
    Player("Will Riley", "SG/SF", 20, 8.5, 3.0, 1.5, 0.6, 0.3, 0.43, 0.38, 106, 114, 18, False, 0.08),
    Player("Justin Champagnie", "PF", 25, 9.0, 6.0, 1.5, 0.7, 0.6, 0.48, 0.35, 107, 112, 20, False, 0.12),
    Player("Marvin Bagley III", "C", 27, 8.0, 6.0, 1.0, 0.5, 0.6, 0.50, 0.28, 105, 115, 16, False, 0.25),
    Player("Corey Kispert", "SF", 27, 9.5, 3.0, 1.5, 0.5, 0.2, 0.45, 0.42, 110, 114, 18, False, 0.15),
    Player("Malaki Branham", "SG", 22, 7.0, 2.5, 2.0, 0.5, 0.2, 0.42, 0.34, 104, 116, 14, False, 0.10),
    Player("Cam Whitmore", "SF/PF", 22, 7.5, 4.0, 1.0, 0.6, 0.4, 0.44, 0.33, 106, 113, 14, False, 0.20),
    Player("AJ Johnson", "PG", 21, 5.5, 2.0, 3.0, 0.6, 0.1, 0.40, 0.32, 102, 115, 12, False, 0.08),
    Player("Tristan Vukcevic", "C", 22, 5.0, 4.0, 1.0, 0.3, 0.8, 0.48, 0.30, 104, 112, 10, False, 0.10),
]

# All 30 NBA teams with estimated team ratings for 2026-27
# Rating scale: 0-100 (higher = better)
nba_teams = {
    # Eastern Conference
    "Boston Celtics": {"off": 88, "def": 92, "conference": "East"},
    "New York Knicks": {"off": 84, "def": 86, "conference": "East"},
    "Milwaukee Bucks": {"off": 86, "def": 84, "conference": "East"},
    "Cleveland Cavaliers": {"off": 85, "def": 88, "conference": "East"},
    "Philadelphia 76ers": {"off": 82, "def": 80, "conference": "East"},
    "Miami Heat": {"off": 80, "def": 84, "conference": "East"},
    "Indiana Pacers": {"off": 84, "def": 78, "conference": "East"},
    "Orlando Magic": {"off": 78, "def": 85, "conference": "East"},
    "Atlanta Hawks": {"off": 82, "def": 76, "conference": "East"},
    "Chicago Bulls": {"off": 76, "def": 78, "conference": "East"},
    "Brooklyn Nets": {"off": 74, "def": 76, "conference": "East"},
    "Toronto Raptors": {"off": 75, "def": 74, "conference": "East"},
    "Detroit Pistons": {"off": 72, "def": 75, "conference": "East"},
    "Charlotte Hornets": {"off": 74, "def": 72, "conference": "East"},
    "Washington Wizards": {"off": 79, "def": 74, "conference": "East"},  # Will calculate dynamically
    
    # Western Conference
    "Oklahoma City Thunder": {"off": 90, "def": 91, "conference": "West"},
    "Denver Nuggets": {"off": 87, "def": 84, "conference": "West"},
    "Minnesota Timberwolves": {"off": 82, "def": 88, "conference": "West"},
    "Dallas Mavericks": {"off": 86, "def": 82, "conference": "West"},
    "Phoenix Suns": {"off": 85, "def": 80, "conference": "West"},
    "Los Angeles Lakers": {"off": 83, "def": 79, "conference": "West"},
    "Sacramento Kings": {"off": 84, "def": 78, "conference": "West"},
    "Golden State Warriors": {"off": 82, "def": 80, "conference": "West"},
    "Houston Rockets": {"off": 80, "def": 82, "conference": "West"},
    "Los Angeles Clippers": {"off": 78, "def": 82, "conference": "West"},
    "Memphis Grizzlies": {"off": 81, "def": 80, "conference": "West"},
    "New Orleans Pelicans": {"off": 79, "def": 78, "conference": "West"},
    "San Antonio Spurs": {"off": 80, "def": 76, "conference": "West"},
    "Portland Trail Blazers": {"off": 74, "def": 73, "conference": "West"},
    "Utah Jazz": {"off": 72, "def": 74, "conference": "West"},
}

def calculate_team_rating(roster: List[Player]) -> Tuple[float, float]:
    """Calculate team offensive and defensive ratings based on roster"""
    total_off = 0
    total_def = 0
    total_minutes = 0
    
    for player in roster:
        weight = player.minutes / 48  # Weight by playing time
        total_off += player.off_rating * weight
        total_def += player.def_rating * weight
        total_minutes += player.minutes
    
    # Normalize and add chemistry bonus for young teams
    avg_age = np.mean([p.age for p in roster[:8]])  # Top 8 rotation players
    chemistry_bonus = max(0, (25 - avg_age) * 0.3)  # Young teams have upside
    
    # Trae Young specific offensive boost
    trae_boost = 5  # His presence elevates offense significantly
    
    off_rating = (total_off / (total_minutes/48)) + chemistry_bonus + trae_boost
    def_rating = (total_def / (total_minutes/48)) - chemistry_bonus * 0.5  # Defense takes longer
    
    # Scale to 0-100
    off_rating = min(100, max(0, (off_rating - 100) * 2 + 80))
    def_rating = min(100, max(0, (120 - def_rating) * 2 + 60))
    
    return off_rating, def_rating

def simulate_game(home_team: str, away_team: str, teams: dict, home_advantage: float = 3.0) -> Tuple[str, int, int]:
    """Simulate a single game between two teams"""
    home_off = teams[home_team]["off"]
    home_def = teams[home_team]["def"]
    away_off = teams[away_team]["off"]
    away_def = teams[away_team]["def"]
    
    # Calculate expected scoring
    home_expected = (home_off + (100 - away_def)) / 2 + home_advantage
    away_expected = (away_off + (100 - home_def)) / 2
    
    # Add variance (NBA games have high variance)
    home_score = int(np.random.normal(home_expected + 60, 12))
    away_score = int(np.random.normal(away_expected + 60, 12))
    
    # Ensure no ties
    while home_score == away_score:
        if random.random() > 0.5:
            home_score += 1
        else:
            away_score += 1
    
    # Clamp scores to reasonable range
    home_score = max(85, min(145, home_score))
    away_score = max(85, min(145, away_score))
    
    winner = home_team if home_score > away_score else away_team
    return winner, home_score, away_score

def generate_schedule() -> List[Dict]:
    """Generate a realistic 82-game NBA schedule for each team"""
    teams_list = list(nba_teams.keys())
    schedule = []
    
    # Each team plays 82 games:
    # - 4 games vs 4 division opponents (16 games)
    # - 4 games vs 6 non-division conference opponents (24 games)  
    # - 3 games vs 4 non-division conference opponents (12 games)
    # - 2 games vs 15 other conference teams (30 games)
    # Total: 82 games
    
    # Simplified: Generate random matchups ensuring 82 games per team
    game_count = {team: 0 for team in teams_list}
    
    game_id = 0
    attempts = 0
    max_attempts = 50000
    
    while min(game_count.values()) < 82 and attempts < max_attempts:
        attempts += 1
        
        # Pick two random teams that haven't played 82 games
        available_teams = [t for t in teams_list if game_count[t] < 82]
        if len(available_teams) < 2:
            break
            
        team1, team2 = random.sample(available_teams, 2)
        
        # Determine home/away
        if random.random() > 0.5:
            home, away = team1, team2
        else:
            home, away = team2, team1
        
        schedule.append({
            "game_id": game_id,
            "home": home,
            "away": away
        })
        
        game_count[team1] += 1
        game_count[team2] += 1
        game_id += 1
    
    return schedule

def simulate_regular_season(teams: dict) -> Dict[str, Dict]:
    """Simulate full 82-game regular season"""
    print("Generating schedule...")
    schedule = generate_schedule()
    
    # Initialize standings
    standings = {team: {"wins": 0, "losses": 0, "points_for": 0, "points_against": 0, 
                        "home_wins": 0, "home_losses": 0, "away_wins": 0, "away_losses": 0,
                        "conference": data["conference"]} 
                 for team, data in teams.items()}
    
    wizards_games = []
    
    print(f"Simulating {len(schedule)} games...")
    for game in schedule:
        home = game["home"]
        away = game["away"]
        
        winner, home_score, away_score = simulate_game(home, away, teams)
        
        # Update standings
        if winner == home:
            standings[home]["wins"] += 1
            standings[home]["home_wins"] += 1
            standings[away]["losses"] += 1
            standings[away]["away_losses"] += 1
        else:
            standings[away]["wins"] += 1
            standings[away]["away_wins"] += 1
            standings[home]["losses"] += 1
            standings[home]["home_losses"] += 1
        
        standings[home]["points_for"] += home_score
        standings[home]["points_against"] += away_score
        standings[away]["points_for"] += away_score
        standings[away]["points_against"] += home_score
        
        # Track Wizards games
        if home == "Washington Wizards" or away == "Washington Wizards":
            wizards_games.append({
                "opponent": away if home == "Washington Wizards" else home,
                "home": home == "Washington Wizards",
                "wizards_score": home_score if home == "Washington Wizards" else away_score,
                "opp_score": away_score if home == "Washington Wizards" else home_score,
                "result": "W" if winner == "Washington Wizards" else "L"
            })
    
    return standings, wizards_games

def get_playoff_seeding(standings: Dict) -> Tuple[List, List]:
    """Determine playoff seeding for each conference"""
    east_teams = [(team, data) for team, data in standings.items() if data["conference"] == "East"]
    west_teams = [(team, data) for team, data in standings.items() if data["conference"] == "West"]
    
    # Sort by wins, then point differential as tiebreaker
    east_sorted = sorted(east_teams, key=lambda x: (x[1]["wins"], x[1]["points_for"] - x[1]["points_against"]), reverse=True)
    west_sorted = sorted(west_teams, key=lambda x: (x[1]["wins"], x[1]["points_for"] - x[1]["points_against"]), reverse=True)
    
    # Top 6 get direct playoff berth, 7-10 play-in
    east_playoff = east_sorted[:10]
    west_playoff = west_sorted[:10]
    
    return east_playoff, west_playoff

def simulate_playoff_series(team1: str, team2: str, teams: dict, team1_seed: int, team2_seed: int) -> Tuple[str, int, int]:
    """Simulate a best-of-7 playoff series"""
    team1_wins = 0
    team2_wins = 0
    
    # Higher seed gets home court (games 1,2,5,7)
    home_games_team1 = [1, 2, 5, 7] if team1_seed < team2_seed else [3, 4, 6]
    
    game_num = 0
    while team1_wins < 4 and team2_wins < 4:
        game_num += 1
        
        # Determine home team
        if game_num in home_games_team1:
            home, away = team1, team2
        else:
            home, away = team2, team1
        
        # Playoff intensity - reduce variance slightly, increase defense importance
        winner, _, _ = simulate_game(home, away, teams, home_advantage=4.0)
        
        if winner == team1:
            team1_wins += 1
        else:
            team2_wins += 1
    
    winner = team1 if team1_wins == 4 else team2
    return winner, team1_wins, team2_wins

def simulate_play_in(east_standings: List, west_standings: List, teams: dict) -> Tuple[List, List]:
    """Simulate play-in tournament"""
    print("\n=== PLAY-IN TOURNAMENT ===\n")
    
    def run_play_in(conf_standings: List, conf_name: str) -> List:
        # 7 vs 8: Winner gets 7 seed
        # 9 vs 10: Loser eliminated
        # Loser of 7v8 vs Winner of 9v10: Winner gets 8 seed
        
        seed_7 = conf_standings[6][0]
        seed_8 = conf_standings[7][0]
        seed_9 = conf_standings[8][0]
        seed_10 = conf_standings[9][0]
        
        print(f"{conf_name} Play-In:")
        
        # 7 vs 8
        winner_78, s1, s2 = simulate_game(seed_7, seed_8, teams)
        loser_78 = seed_8 if winner_78 == seed_7 else seed_7
        print(f"  7/8 Game: {seed_7} vs {seed_8} -> Winner: {winner_78}")
        
        # 9 vs 10
        winner_910, s1, s2 = simulate_game(seed_9, seed_10, teams)
        print(f"  9/10 Game: {seed_9} vs {seed_10} -> Winner: {winner_910}")
        
        # Final play-in
        final_winner, s1, s2 = simulate_game(loser_78, winner_910, teams)
        print(f"  Final: {loser_78} vs {winner_910} -> 8 Seed: {final_winner}")
        
        # Return final 8 playoff teams
        playoff_teams = [t[0] for t in conf_standings[:6]]
        playoff_teams.append(winner_78)  # 7 seed
        playoff_teams.append(final_winner)  # 8 seed
        
        return playoff_teams
    
    east_playoff_teams = run_play_in(east_standings, "Eastern Conference")
    west_playoff_teams = run_play_in(west_standings, "Western Conference")
    
    return east_playoff_teams, west_playoff_teams

def simulate_playoffs(east_teams: List, west_teams: List, teams: dict, standings: dict) -> str:
    """Simulate full NBA playoffs"""
    print("\n" + "="*60)
    print("=== NBA PLAYOFFS ===")
    print("="*60)
    
    def run_conference_playoffs(conf_teams: List, conf_name: str) -> str:
        print(f"\n{conf_name} Conference Playoffs:")
        print("-" * 40)
        
        # First Round
        print(f"\n{conf_name} First Round:")
        matchups = [(0, 7), (1, 6), (2, 5), (3, 4)]  # 1v8, 2v7, 3v6, 4v5
        round_2 = []
        
        for high_seed, low_seed in matchups:
            team1 = conf_teams[high_seed]
            team2 = conf_teams[low_seed]
            winner, w1, w2 = simulate_playoff_series(team1, team2, teams, high_seed+1, low_seed+1)
            print(f"  ({high_seed+1}) {team1} vs ({low_seed+1}) {team2}: {winner} wins {max(w1,w2)}-{min(w1,w2)}")
            round_2.append(winner)
        
        # Conference Semifinals
        print(f"\n{conf_name} Semifinals:")
        conf_finals = []
        
        # Reseed: highest remaining vs lowest remaining
        seeds = []
        for team in round_2:
            idx = conf_teams.index(team)
            seeds.append((team, idx))
        seeds.sort(key=lambda x: x[1])
        
        team1, team2 = seeds[0][0], seeds[3][0]
        winner1, w1, w2 = simulate_playoff_series(team1, team2, teams, seeds[0][1]+1, seeds[3][1]+1)
        print(f"  {team1} vs {team2}: {winner1} wins {max(w1,w2)}-{min(w1,w2)}")
        conf_finals.append(winner1)
        
        team1, team2 = seeds[1][0], seeds[2][0]
        winner2, w1, w2 = simulate_playoff_series(team1, team2, teams, seeds[1][1]+1, seeds[2][1]+1)
        print(f"  {team1} vs {team2}: {winner2} wins {max(w1,w2)}-{min(w1,w2)}")
        conf_finals.append(winner2)
        
        # Conference Finals
        print(f"\n{conf_name} Finals:")
        cf_winner, w1, w2 = simulate_playoff_series(conf_finals[0], conf_finals[1], teams, 1, 2)
        print(f"  {conf_finals[0]} vs {conf_finals[1]}: {cf_winner} wins {max(w1,w2)}-{min(w1,w2)}")
        
        return cf_winner
    
    east_champ = run_conference_playoffs(east_teams, "Eastern")
    west_champ = run_conference_playoffs(west_teams, "Western")
    
    # NBA Finals
    print("\n" + "="*60)
    print("=== NBA FINALS ===")
    print("="*60)
    print(f"\n{east_champ} vs {west_champ}")
    
    nba_champ, w1, w2 = simulate_playoff_series(east_champ, west_champ, teams, 1, 1)
    print(f"\n🏆 NBA CHAMPION: {nba_champ} wins {max(w1,w2)}-{min(w1,w2)} 🏆")
    
    return nba_champ

def project_player_stats(roster: List[Player], team_pace: float = 102) -> Dict:
    """Project individual player statistics for the season"""
    projections = {}
    
    for player in roster:
        # Adjust for pace and playing time
        games_played = int(82 * (1 - player.injury_prone * random.random()))
        
        # Add some variance to stats
        variance = 0.1
        ppg = max(0, player.ppg * (1 + random.uniform(-variance, variance)))
        rpg = max(0, player.rpg * (1 + random.uniform(-variance, variance)))
        apg = max(0, player.apg * (1 + random.uniform(-variance, variance)))
        
        projections[player.name] = {
            "games": games_played,
            "ppg": round(ppg, 1),
            "rpg": round(rpg, 1),
            "apg": round(apg, 1),
            "spg": round(player.spg, 1),
            "bpg": round(player.bpg, 1),
            "fg_pct": round(player.fg_pct * 100, 1),
            "three_pct": round(player.three_pct * 100, 1),
            "mpg": round(player.minutes, 1)
        }
    
    return projections

def main():
    print("="*70)
    print("WASHINGTON WIZARDS 2026-27 SEASON SIMULATION")
    print("="*70)
    print("\nAssumptions:")
    print("- Wizards draft AJ Dybantsa with #1 overall pick")
    print("- Starting 5: Trae Young, Tre Johnson, Kyshawn George, Bilal Coulibaly, Alex Sarr")
    print("- Key bench: AJ Dybantsa (6th man), Bub Carrington, Will Riley, Corey Kispert")
    print("-"*70)
    
    # Calculate Wizards team rating
    wiz_off, wiz_def = calculate_team_rating(wizards_roster)
    nba_teams["Washington Wizards"]["off"] = wiz_off
    nba_teams["Washington Wizards"]["def"] = wiz_def
    
    print(f"\nProjected Wizards Team Ratings:")
    print(f"  Offensive Rating: {wiz_off:.1f}")
    print(f"  Defensive Rating: {wiz_def:.1f}")
    print(f"  (League average: ~80)")
    
    # Simulate regular season
    print("\n" + "="*70)
    print("REGULAR SEASON SIMULATION")
    print("="*70)
    
    standings, wizards_games = simulate_regular_season(nba_teams)
    
    # Display standings
    print("\n" + "="*70)
    print("FINAL REGULAR SEASON STANDINGS")
    print("="*70)
    
    # Eastern Conference
    east_teams = [(team, data) for team, data in standings.items() if data["conference"] == "East"]
    east_sorted = sorted(east_teams, key=lambda x: (x[1]["wins"], x[1]["points_for"] - x[1]["points_against"]), reverse=True)
    
    print("\nEASTERN CONFERENCE:")
    print("-" * 50)
    print(f"{'Seed':<5}{'Team':<25}{'W':<5}{'L':<5}{'PCT':<8}{'PF/G':<8}{'PA/G':<8}")
    print("-" * 50)
    
    for i, (team, data) in enumerate(east_sorted):
        total_games = data["wins"] + data["losses"]
        pct = data["wins"] / total_games if total_games > 0 else 0
        ppg = data["points_for"] / total_games if total_games > 0 else 0
        pag = data["points_against"] / total_games if total_games > 0 else 0
        
        marker = "**" if team == "Washington Wizards" else "  "
        seed_marker = "★" if i < 6 else ("○" if i < 10 else " ")
        print(f"{seed_marker}{i+1:<4}{marker}{team:<23}{data['wins']:<5}{data['losses']:<5}{pct:.3f}   {ppg:.1f}    {pag:.1f}")
    
    # Western Conference
    west_teams = [(team, data) for team, data in standings.items() if data["conference"] == "West"]
    west_sorted = sorted(west_teams, key=lambda x: (x[1]["wins"], x[1]["points_for"] - x[1]["points_against"]), reverse=True)
    
    print("\nWESTERN CONFERENCE:")
    print("-" * 50)
    print(f"{'Seed':<5}{'Team':<25}{'W':<5}{'L':<5}{'PCT':<8}{'PF/G':<8}{'PA/G':<8}")
    print("-" * 50)
    
    for i, (team, data) in enumerate(west_sorted):
        total_games = data["wins"] + data["losses"]
        pct = data["wins"] / total_games if total_games > 0 else 0
        ppg = data["points_for"] / total_games if total_games > 0 else 0
        pag = data["points_against"] / total_games if total_games > 0 else 0
        
        seed_marker = "★" if i < 6 else ("○" if i < 10 else " ")
        print(f"{seed_marker}{i+1:<4}  {team:<23}{data['wins']:<5}{data['losses']:<5}{pct:.3f}   {ppg:.1f}    {pag:.1f}")
    
    print("\n★ = Direct playoff berth | ○ = Play-in tournament")
    
    # Wizards season summary
    wiz_data = standings["Washington Wizards"]
    wiz_rank = [i+1 for i, (t, _) in enumerate(east_sorted) if t == "Washington Wizards"][0]
    
    print("\n" + "="*70)
    print("WASHINGTON WIZARDS SEASON SUMMARY")
    print("="*70)
    print(f"\nFinal Record: {wiz_data['wins']}-{wiz_data['losses']}")
    print(f"Eastern Conference Seed: #{wiz_rank}")
    print(f"Home Record: {wiz_data['home_wins']}-{wiz_data['home_losses']}")
    print(f"Away Record: {wiz_data['away_wins']}-{wiz_data['away_losses']}")
    
    total_games = wiz_data['wins'] + wiz_data['losses']
    print(f"Points Per Game: {wiz_data['points_for']/total_games:.1f}")
    print(f"Points Allowed Per Game: {wiz_data['points_against']/total_games:.1f}")
    print(f"Point Differential: {(wiz_data['points_for']-wiz_data['points_against'])/total_games:+.1f}")
    
    # Player projections
    print("\n" + "="*70)
    print("WIZARDS PLAYER STAT PROJECTIONS (2026-27)")
    print("="*70)
    
    player_stats = project_player_stats(wizards_roster)
    
    print(f"\n{'Player':<20}{'GP':<5}{'MPG':<6}{'PPG':<6}{'RPG':<6}{'APG':<6}{'FG%':<6}{'3P%':<6}")
    print("-" * 65)
    
    # Sort by PPG
    sorted_players = sorted(player_stats.items(), key=lambda x: x[1]["ppg"], reverse=True)
    
    for player, stats in sorted_players:
        print(f"{player:<20}{stats['games']:<5}{stats['mpg']:<6}{stats['ppg']:<6}{stats['rpg']:<6}{stats['apg']:<6}{stats['fg_pct']:<6}{stats['three_pct']:<6}")
    
    # Playoffs (if Wizards make it)
    if wiz_rank <= 10:
        print("\n" + "="*70)
        print("PLAYOFF SIMULATION")
        print("="*70)
        
        east_playoff_seeds, west_playoff_seeds = simulate_play_in(east_sorted, west_sorted, nba_teams)
        
        # Check if Wizards made playoffs
        if "Washington Wizards" in east_playoff_seeds:
            wiz_playoff_seed = east_playoff_seeds.index("Washington Wizards") + 1
            print(f"\n🏀 WIZARDS MAKE PLAYOFFS AS #{wiz_playoff_seed} SEED! 🏀")
            
            nba_champion = simulate_playoffs(east_playoff_seeds, west_playoff_seeds, nba_teams, standings)
            
            if nba_champion == "Washington Wizards":
                print("\n" + "🎉"*35)
                print("🏆 WASHINGTON WIZARDS WIN THE 2027 NBA CHAMPIONSHIP! 🏆")
                print("🎉"*35)
        else:
            print("\n❌ Wizards eliminated in Play-In Tournament")
    else:
        print(f"\n❌ Wizards miss playoffs (#{wiz_rank} seed)")
    
    # Final analysis
    print("\n" + "="*70)
    print("SIMULATION ANALYSIS")
    print("="*70)
    
    win_improvement = wiz_data['wins'] - 18  # Compared to 2024-25 18 wins
    print(f"\nWin Improvement from 2024-25: +{win_improvement} games")
    
    if wiz_rank <= 6:
        print("Playoff Status: DIRECT PLAYOFF BERTH")
    elif wiz_rank <= 10:
        print("Playoff Status: PLAY-IN TOURNAMENT")
    else:
        print("Playoff Status: LOTTERY")
    
    print("\nKey Takeaways:")
    print(f"- Trae Young's playmaking elevated the offense significantly")
    print(f"- AJ Dybantsa provides instant impact as a 6th man scorer")
    print(f"- Alex Sarr continues All-Star trajectory with {player_stats['Alex Sarr']['ppg']} PPG, {player_stats['Alex Sarr']['rpg']} RPG, {player_stats['Alex Sarr']['bpg']} BPG")
    print(f"- Defense remains a work in progress")
    
    return standings, wizards_games, player_stats

def run_multiple_simulations(n_sims: int = 100):
    """Run multiple season simulations to get a distribution of outcomes"""
    print("\n" + "="*70)
    print(f"RUNNING {n_sims} SEASON SIMULATIONS FOR STATISTICAL RELIABILITY")
    print("="*70)
    
    results = {
        "wins": [],
        "losses": [],
        "seed": [],
        "made_playoffs": 0,
        "made_play_in": 0,
        "won_first_round": 0,
        "made_conf_finals": 0,
        "made_finals": 0,
        "won_championship": 0,
    }
    
    # Calculate Wizards team rating once
    wiz_off, wiz_def = calculate_team_rating(wizards_roster)
    nba_teams["Washington Wizards"]["off"] = wiz_off
    nba_teams["Washington Wizards"]["def"] = wiz_def
    
    for sim in range(n_sims):
        if (sim + 1) % 10 == 0:
            print(f"  Simulation {sim + 1}/{n_sims}...")
        
        # Reset random seed for each simulation
        random.seed(sim * 1000)
        np.random.seed(sim * 1000)
        
        standings, wizards_games = simulate_regular_season(nba_teams)
        
        wiz_data = standings["Washington Wizards"]
        results["wins"].append(wiz_data["wins"])
        results["losses"].append(wiz_data["losses"])
        
        # Get seed
        east_teams = [(team, data) for team, data in standings.items() if data["conference"] == "East"]
        east_sorted = sorted(east_teams, key=lambda x: (x[1]["wins"], x[1]["points_for"] - x[1]["points_against"]), reverse=True)
        wiz_rank = [i+1 for i, (t, _) in enumerate(east_sorted) if t == "Washington Wizards"][0]
        results["seed"].append(wiz_rank)
        
        if wiz_rank <= 10:
            results["made_play_in"] += 1
        if wiz_rank <= 6:
            results["made_playoffs"] += 1
        
        # Simulate playoffs if they made it
        if wiz_rank <= 10:
            west_teams = [(team, data) for team, data in standings.items() if data["conference"] == "West"]
            west_sorted = sorted(west_teams, key=lambda x: (x[1]["wins"], x[1]["points_for"] - x[1]["points_against"]), reverse=True)
            
            # Simplified playoff simulation
            try:
                east_playoff_seeds, west_playoff_seeds = simulate_play_in(east_sorted, west_sorted, nba_teams)
                
                if "Washington Wizards" in east_playoff_seeds:
                    results["made_playoffs"] += 1
                    
                    # Track playoff progress (simplified)
                    wiz_idx = east_playoff_seeds.index("Washington Wizards")
                    opponent_idx = 7 - wiz_idx  # First round matchup
                    
                    opponent = east_playoff_seeds[opponent_idx]
                    winner, w1, w2 = simulate_playoff_series("Washington Wizards", opponent, nba_teams, wiz_idx+1, opponent_idx+1)
                    
                    if winner == "Washington Wizards":
                        results["won_first_round"] += 1
            except:
                pass
    
    return results

def print_simulation_summary(results: dict, n_sims: int):
    """Print summary statistics from multiple simulations"""
    print("\n" + "="*70)
    print("MULTI-SIMULATION SUMMARY")
    print("="*70)
    
    avg_wins = np.mean(results["wins"])
    std_wins = np.std(results["wins"])
    min_wins = np.min(results["wins"])
    max_wins = np.max(results["wins"])
    median_wins = np.median(results["wins"])
    
    avg_seed = np.mean(results["seed"])
    
    print(f"\nREGULAR SEASON PROJECTIONS ({n_sims} simulations):")
    print("-" * 50)
    print(f"Average Wins: {avg_wins:.1f} (±{std_wins:.1f})")
    print(f"Win Range: {min_wins} - {max_wins}")
    print(f"Median Wins: {median_wins:.0f}")
    print(f"Average Seed: {avg_seed:.1f}")
    
    print(f"\nPLAYOFF PROBABILITIES:")
    print("-" * 50)
    print(f"Make Play-In: {results['made_play_in']/n_sims*100:.1f}%")
    print(f"Direct Playoff Berth: {results['made_playoffs']/n_sims*100:.1f}%")
    print(f"Win First Round: {results['won_first_round']/n_sims*100:.1f}%")
    
    # Win distribution
    print(f"\nWIN DISTRIBUTION:")
    print("-" * 50)
    
    ranges = [(20, 29), (30, 34), (35, 39), (40, 44), (45, 49), (50, 54), (55, 59), (60, 65)]
    for low, high in ranges:
        count = sum(1 for w in results["wins"] if low <= w <= high)
        pct = count / n_sims * 100
        bar = "█" * int(pct / 2)
        print(f"  {low}-{high} wins: {bar} {pct:.1f}% ({count} sims)")

if __name__ == "__main__":
    # Run single detailed simulation
    print("\n" + "="*70)
    print("SINGLE DETAILED SIMULATION")
    print("="*70)
    standings, wizards_games, player_stats = main()
    
    # Run multiple simulations for statistical reliability
    n_sims = 50
    results = run_multiple_simulations(n_sims)
    print_simulation_summary(results, n_sims)
