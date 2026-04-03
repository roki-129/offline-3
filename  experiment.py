import time
import random
import json
from utils import GameState
from minimax import MinimaxAgent, RandomAgent
from heuristics import HEURISTIC_FUNCTIONS

class GameExperiment:
    def __init__(self):
        self.results = {}
    
    def play_game(self, agent1, agent2, agent1_name, agent2_name, max_moves=200):
        """Play a single game between two agents"""
        state = GameState()
        move_count = 0
        start_time = time.time()
        
        players = {'R': (agent1, agent1_name), 'B': (agent2, agent2_name)}
        
        while not state.is_terminal() and move_count < max_moves:
            current_player = state.current_player
            agent, agent_name = players[current_player]
            
            # Get move from agent
            try:
                value, move = agent.minimax_search(state, current_player)
                if move is None:
                    break
                
                # Make move
                state.make_move(move[0], move[1], current_player)
                move_count += 1
                
            except Exception as e:
                print(f"Error in {agent_name}: {e}")
                break
        
        end_time = time.time()
        game_duration = end_time - start_time
        
        winner = state.get_winner()
        if winner == 'R':
            winner_name = agent1_name
        elif winner == 'B':
            winner_name = agent2_name
        else:
            winner_name = 'Draw'
        
        return {
            'winner': winner_name,
            'moves': move_count,
            'duration': game_duration,
            'red_orbs': state.count_orbs('R'),
            'blue_orbs': state.count_orbs('B')
        }
    
    def run_heuristic_comparison(self, num_games=10, depth=3):
        """Compare different heuristics"""
        print("Running heuristic comparison...")
        
        heuristics = ['orb_count', 'territory', 'proximity', 'stability', 'chain', 'combined']
        results = {}
        
        for h1 in heuristics:
            results[h1] = {}
            for h2 in heuristics:
                if h1 != h2:
                    print(f"Testing {h1} vs {h2}...")
                    
                    agent1 = MinimaxAgent(h1, depth, time_limit=3.0)
                    agent2 = MinimaxAgent(h2, depth, time_limit=3.0)
                    
                    wins = {'agent1': 0, 'agent2': 0, 'draw': 0}
                    total_moves = 0
                    total_time = 0
                    
                    for game in range(num_games):
                        result = self.play_game(agent1, agent2, h1, h2)
                        
                        if result['winner'] == h1:
                            wins['agent1'] += 1
                        elif result['winner'] == h2:
                            wins['agent2'] += 1
                        else:
                            wins['draw'] += 1
                        
                        total_moves += result['moves']
                        total_time += result['duration']
                    
                    results[h1][h2] = {
                        'wins': wins['agent1'],
                        'losses': wins['agent2'],
                        'draws': wins['draw'],
                        'win_rate': wins['agent1'] / num_games,
                        'avg_moves': total_moves / num_games,
                        'avg_time': total_time / num_games
                    }
        
        return results
    
    def run_depth_analysis(self, heuristic='combined', depths=[2, 3, 4, 5], num_games=5):
        """Analyze performance at different search depths"""
        print("Running depth analysis...")
        
        results = {}
        random_agent = RandomAgent()
        
        for depth in depths:
            print(f"Testing depth {depth}...")
            
            agent = MinimaxAgent(heuristic, depth, time_limit=5.0)
            
            wins = 0
            total_moves = 0
            total_time = 0
            total_nodes = 0
            
            for game in range(num_games):
                result = self.play_game(agent, random_agent, f"{heuristic}_d{depth}", "random")
                
                if result['winner'] == f"{heuristic}_d{depth}":
                    wins += 1
                
                total_moves += result['moves']
                total_time += result['duration']
                total_nodes += agent.nodes_expanded
            
            results[depth] = {
                'win_rate': wins / num_games,
                'avg_moves': total_moves / num_games,
                'avg_time': total_time / num_games,
                'avg_nodes': total_nodes / num_games
            }
        
        return results
    
    def run_random_vs_ai(self, heuristics=['combined'], depths=[3], num_games=10):
        """Test AI agents against random player"""
        print("Running AI vs Random tests...")
        
        results = {}
        random_agent = RandomAgent()
        
        for heuristic in heuristics:
            results[heuristic] = {}
            for depth in depths:
                print(f"Testing {heuristic} (depth {depth}) vs Random...")
                
                agent = MinimaxAgent(heuristic, depth, time_limit=3.0)
                
                wins = 0
                total_moves = 0
                total_time = 0
                
                for game in range(num_games):
                    result = self.play_game(agent, random_agent, f"{heuristic}_d{depth}", "random")
                    
                    if result['winner'] == f"{heuristic}_d{depth}":
                        wins += 1
                    
                    total_moves += result['moves']
                    total_time += result['duration']
                
                results[heuristic][depth] = {
                    'win_rate': wins / num_games,
                    'avg_moves': total_moves / num_games,
                    'avg_time': total_time / num_games
                }
        
        return results
    
    def save_results(self, results, filename):
        """Save results to JSON file"""
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to {filename}")
    
    def print_results(self, results, title):
        """Print results in a readable format"""
        print(f"\n{'='*50}")
        print(f"{title}")
        print(f"{'='*50}")
        
        if isinstance(results, dict):
            for key, value in results.items():
                print(f"\n{key}:")
                if isinstance(value, dict):
                    for k, v in value.items():
                        if isinstance(v, dict):
                            print(f"  {k}: {v}")
                        else:
                            print(f"  {k}: {v}")
                else:
                    print(f"  {value}")

def main():
    """Main experimentation function"""
    experiment = GameExperiment()
    
    print("Chain Reaction AI Experimentation")
    print("=================================")
    
    # Test 1: Heuristic Comparison
    print("\n1. Running Heuristic Comparison...")
    heuristic_results = experiment.run_heuristic_comparison(num_games=5, depth=3)
    experiment.print_results(heuristic_results, "Heuristic Comparison Results")
    experiment.save_results(heuristic_results, "heuristic_comparison.json")
    
    # Test 2: Depth Analysis
    print("\n2. Running Depth Analysis...")
    depth_results = experiment.run_depth_analysis(num_games=3)
    experiment.print_results(depth_results, "Depth Analysis Results")
    experiment.save_results(depth_results, "depth_analysis.json")
    
    # Test 3: AI vs Random
    print("\n3. Running AI vs Random...")
    random_results = experiment.run_random_vs_ai(
        heuristics=['orb_count', 'combined'], 
        depths=[2, 3, 4], 
        num_games=5
    )
    experiment.print_results(random_results, "AI vs Random Results")
    experiment.save_results(random_results, "ai_vs_random.json")
    
    print("\nExperimentation completed!")
    print("Check the generated JSON files for detailed results.")

if __name__ == "__main__":
    main()