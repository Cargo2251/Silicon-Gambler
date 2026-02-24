import numpy as np
from tqdm import tqdm
from game import LiarsDiceGame, Player
from agent import QLearningAgent
import matplotlib.pyplot as plt
import random 
import os
import argparse

# Reward constants
REWARD_WIN_GAME = 10
REWARD_LOSE_GAME = -10
REWARD_WIN_ROUND = 1
REWARD_LOSE_ROUND = -1
REWARD_STEP = 0 

# Define the models directory
MODELS_DIR = "Models"


# --- Updated State and Action to Track ---
TRACKED_STATE_KEY = "(1, 1, 1, 1, 1, 0)_None_early"
# Action: Bet three 1s
TRACKED_ACTION = (3, 1, False)
# --- End Update ---


def train_agents(num_episodes: int = 10000, eval_interval: int = 100, rounds_per_game: int = 5, load_existing_models: bool = False):
    # Initialize agents with different difficulty levels
    agents = {}
    difficulties = ['easy', 'medium', 'hard']

    # Ensure the Models directory exists
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)
        print(f"Created directory: {MODELS_DIR}")

    for difficulty in difficulties:
        agent = QLearningAgent(difficulty=difficulty)
        if load_existing_models:
            load_path = os.path.join(MODELS_DIR, f'agent_{difficulty}.pt')
            try:
                agent.load(load_path)
                print(f"Successfully loaded existing model for {difficulty} agent from {load_path}")
            except FileNotFoundError:
                print(f"Warning: Model file not found at {load_path}. Initializing new {difficulty} agent.")
            except Exception as e: # Catch other potential loading errors
                print(f"Warning: Error loading model from {load_path}: {e}. Initializing new {difficulty} agent.")
        else:
            print(f"Initializing new {difficulty} agent.")
        agents[difficulty] = agent


    # Training metrics
    win_rates = {difficulty: [] for difficulty in agents.keys()}
    avg_scores = {difficulty: [] for difficulty in agents.keys()} # Track average score difference
    q_value_history = {difficulty: [] for difficulty in agents.keys()} # Track Q-value for specific state-action
    eval_episodes = 50

    # Training loop
    for episode in tqdm(range(num_episodes)):
        # --- Evaluation Phase ---
        if episode % eval_interval == 0:
            for difficulty, agent_to_eval in agents.items():
                wins = 0
                total_score_diff = 0
                # Define the opponent for evaluation
                opponent_agent_key = 'medium'
                if difficulty == 'medium': # Medium agent plays against hard
                    opponent_agent_key = 'hard'
                opponent_agent = agents[opponent_agent_key]

                for _ in range(eval_episodes):
                    # Create a new game for evaluation
                    # Player 0 is the agent being evaluated, Player 1 is the opponent
                    eval_game = LiarsDiceGame(player_name="AgentEval", rounds_to_win=rounds_per_game)
                    eval_game.player.name = "AgentEval_0" # Agent is player 0
                    eval_game.opponent.name = "AgentEval_1" # Opponent is player 1

                    # Randomly decide who starts the first round
                    eval_game.last_round_winner = None 
                    eval_game.current_player = random.choice([eval_game.player, eval_game.opponent])

                    eval_game.start_round() # Start the first round
                    eval_done = False

                    while not eval_done:
                        state = eval_game.get_state()
                        current_player_obj = eval_game.current_player
                        is_agent_turn = (current_player_obj == eval_game.player) # Agent is game.player (index 0)

                        valid_actions = eval_game.get_valid_actions()
                        if not valid_actions: # Handle rare case of no valid actions
                             if eval_game.current_bet:
                                 action = (0, 0, True) # Liar action tuple
                             else:
                                 print(f"Warning: No valid actions and no current bet in eval episode {episode}.")
                                 break

                        elif is_agent_turn:
                            action = agent_to_eval.select_action(state, valid_actions)
                        else: # Opponent's turn
                            action = opponent_agent.select_action(state, valid_actions)

                        if action is None: # Agent might return None if no valid actions
                            print(f"Warning: Agent returned None action in eval episode {episode}.")
                            if eval_game.current_bet: action = (0, 0, True) # Default to liar if possible
                            else: break

                        quantity, face, is_liar = action
                        round_over_before_action = eval_game.is_round_over()
                        action_successful = False

                        if is_liar:
                            action_successful = eval_game.liar(current_player_obj)
                        else:
                            action_successful = eval_game.place_bet(current_player_obj, quantity, face)

                        if not action_successful:
                             # Handle invalid action selection by agent 
                             print(f"Warning: Agent selected invalid action {action} in eval episode {episode}. State: {state}")
                             if eval_game.current_bet:
                                 eval_game.liar(current_player_obj)
                             else:
                                 break 

                        # Check if round or game ended
                        round_over_after_action = eval_game.is_round_over()
                        eval_done = eval_game.is_game_over()

                        if round_over_after_action and not round_over_before_action:
                            # Start next round if game not over
                            if not eval_done:
                                eval_game.start_round()


                    winner = eval_game.get_winner()
                    if winner == eval_game.player: # Agent (player 0) won
                        wins += 1
                    # Calculate score difference (Agent Score - Opponent Score)
                    scores = eval_game.get_score()
                    total_score_diff += (scores['player'] - scores['opponent'])

                win_rates[difficulty].append(wins / eval_episodes)
                avg_scores[difficulty].append(total_score_diff / eval_episodes)

                if hasattr(agent_to_eval, 'get_q_value') and callable(getattr(agent_to_eval, 'get_q_value')):
                     q_val = agent_to_eval.get_q_value(TRACKED_STATE_KEY, TRACKED_ACTION)
                     q_value_history[difficulty].append(q_val)
                else:
                     q_value_history[difficulty].append(None)
                     if episode == 0: # Print warning only once
                         print(f"Warning: Agent {difficulty} does not have 'get_q_value' method. Cannot track Q-values.")
          

            # Print evaluation results periodically
            print(f"\nEpisode {episode} Evaluation:")
            for diff in agents.keys():
                print(f"  {diff.capitalize()} Agent: Win Rate={win_rates[diff][-1]:.2f}, Avg Score Diff={avg_scores[diff][-1]:.2f}")


        # Randomly pair agents for training games
        agent_keys = list(agents.keys())
        random.shuffle(agent_keys)
        pairs = [(agent_keys[i], agent_keys[(i + 1) % len(agent_keys)]) for i in range(len(agent_keys))]

        for key1, key2 in pairs:
            agent1 = agents[key1]
            agent2 = agents[key2]

            # Create a new game for training
            train_game = LiarsDiceGame(player_name=f"Agent_{key1}", rounds_to_win=rounds_per_game)
            train_game.player.name = f"Agent_{key1}_0" # Agent1 is player 0
            train_game.opponent.name = f"Agent_{key2}_1" # Agent2 is player 1
            agent_map = {train_game.player: agent1, train_game.opponent: agent2} # Map player objects to agents

            # Randomly decide who starts the first round
            train_game.last_round_winner = None
            train_game.current_player = random.choice([train_game.player, train_game.opponent])

            train_game.start_round()
            done = False
            last_state = {}
            last_action = {} 

            while not done:
                current_player_obj = train_game.current_player
                acting_agent = agent_map[current_player_obj]
                state = train_game.get_state()

                valid_actions = train_game.get_valid_actions()
                if not valid_actions:
                    print(f"Warning: No valid actions in training episode {episode}.")
                    if train_game.current_bet: action = (0, 0, True)
                    else: break # End game if stuck

                else:
                    action = acting_agent.select_action(state, valid_actions)

                if action is None:
                    print(f"Warning: Agent returned None action in training episode {episode}.")
                    if train_game.current_bet: action = (0, 0, True)
                    else: break

                # Store state/action *before* taking the step for the acting agent
                last_state[current_player_obj] = state
                last_action[current_player_obj] = action

                # --- Simulate step ---
                quantity, face, is_liar = action
                round_over_before_action = train_game.is_round_over()
                action_successful = False

                if is_liar:
                    action_successful = train_game.liar(current_player_obj)
                else:
                    action_successful = train_game.place_bet(current_player_obj, quantity, face)

                if not action_successful:
                     print(f"Warning: Agent selected invalid action {action} in training episode {episode}. State: {state}")
                     if train_game.current_bet: train_game.liar(current_player_obj) # Force liar
                     else: break # End game


                next_state = train_game.get_state()
                done = train_game.is_game_over()
                round_over_after_action = train_game.is_round_over()

                # Determine rewards based on outcome
                reward_agent1 = REWARD_STEP
                reward_agent2 = REWARD_STEP
                update_non_acting = False 

                if done:
                    # Game ended: Assign final game rewards
                    winner = train_game.get_winner()
                    if winner == train_game.player: # Agent1 won game
                        reward_agent1 = REWARD_WIN_GAME
                        reward_agent2 = REWARD_LOSE_GAME
                    else: # Agent2 won game
                        reward_agent1 = REWARD_LOSE_GAME
                        reward_agent2 = REWARD_WIN_GAME
                    update_non_acting = True # Both agents get the final game reward update

                elif round_over_after_action and not round_over_before_action:
                    # Round ended, but game continues: Assign round rewards
                    if train_game.last_round_winner == train_game.player: # Agent1 won round
                        reward_agent1 = REWARD_WIN_ROUND
                        reward_agent2 = REWARD_LOSE_ROUND
                    else: # Agent2 won round
                        reward_agent1 = REWARD_LOSE_ROUND
                        reward_agent2 = REWARD_WIN_ROUND
                    update_non_acting = True # Both agents get the round reward update

                acting_player_obj = current_player_obj # The player who just acted
                acting_agent = agent_map[acting_player_obj]
                # Determine the correct reward for the agent who just acted
                acting_reward = reward_agent1 if acting_player_obj == train_game.player else reward_agent2

                acting_agent.update(last_state[acting_player_obj], last_action[acting_player_obj],
                                    acting_reward, next_state)
                if update_non_acting:
                    non_acting_player_obj = train_game.opponent if acting_player_obj == train_game.player else train_game.player
                    non_acting_agent = agent_map[non_acting_player_obj]
                    # Determine the correct reward for the non-acting agent
                    non_acting_reward = reward_agent1 if non_acting_player_obj == train_game.player else reward_agent2
                    # Ensure the non-acting agent took at least one action before this state transition
                    if non_acting_player_obj in last_state:
                        non_acting_agent.update(last_state[non_acting_player_obj], last_action[non_acting_player_obj],
                                                non_acting_reward, next_state)

                # Start next round if round ended but game is not over
                if round_over_after_action and not done:
                    train_game.start_round()


    plt.figure(figsize=(12, 12)) 
    # Plot Win Rates
    plt.subplot(3, 1, 1) 
    for difficulty, rates in win_rates.items():
        eval_points = range(0, num_episodes, eval_interval)
        rates_to_plot = rates[:len(eval_points)]
        plt.plot(eval_points[:len(rates_to_plot)], rates_to_plot, label=f'{difficulty} Win Rate')
    plt.xlabel('Episodes')
    plt.ylabel('Win Rate (vs Medium/Hard)')
    plt.title('Agent Evaluation Performance')
    plt.legend()
    plt.grid(True)

    # Plot Average Score Difference
    plt.subplot(3, 1, 2) 
    for difficulty, scores in avg_scores.items():
        eval_points = range(0, num_episodes, eval_interval)
        scores_to_plot = scores[:len(eval_points)]
        plt.plot(eval_points[:len(scores_to_plot)], scores_to_plot, label=f'{difficulty} Avg Score Diff')
    plt.xlabel('Episodes')
    plt.ylabel('Average Score Difference')
    plt.title('Agent Average Score Difference (vs Medium/Hard)')
    plt.legend()
    plt.grid(True)

    # Plot Q-value Convergence 
    plt.subplot(3, 1, 3) 
    tracked_state_action_str = f"State: {TRACKED_STATE_KEY}, Action: {TRACKED_ACTION}"
    for difficulty, q_values in q_value_history.items():
        eval_points = range(0, num_episodes, eval_interval)
        valid_q_values = [(ep, q) for ep, q in zip(eval_points, q_values[:len(eval_points)]) if q is not None]
        if valid_q_values:
            points, values = zip(*valid_q_values)
            plt.plot(points, values, marker='.', linestyle='-', label=f'{difficulty} Q-value') 
        else:
             plt.plot([], [], label=f'{difficulty} Q-value (N/A)')

    plt.xlabel('Episodes')
    plt.ylabel('Q-value')
    plt.title(f'Q-value Convergence for Specific State-Action\n{tracked_state_action_str}')
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.savefig('training_evaluation_progress.png')
    plt.close()

    # Save trained agents
    for difficulty, agent in agents.items():
        save_path = os.path.join(MODELS_DIR, f'agent_{difficulty}.pt')
        agent.save(save_path)
        print(f"Saved {difficulty} agent to {save_path}")


def evaluate_agent(difficulty: str = 'medium', num_games: int = 100, rounds_per_game: int = 5):
    agent = QLearningAgent(difficulty=difficulty)
    load_path = os.path.join(MODELS_DIR, f'agent_{difficulty}.pt') # Use models dir for loading
    try:
        agent.load(load_path)
        print(f"Successfully loaded model from {load_path}")
    except FileNotFoundError:
        print(f"Error: Agent model file not found at {load_path}. Cannot evaluate.")
        return None, None

    if difficulty == 'easy':
        opponent_difficulty = 'medium' # Easy plays against Medium
    elif difficulty == 'medium':
        opponent_difficulty = 'hard'   # Medium plays against Hard
    else: # Hard plays against Easy
        opponent_difficulty = 'easy'

    opponent = QLearningAgent(difficulty=opponent_difficulty)
    opponent_load_path = os.path.join(MODELS_DIR, f'agent_{opponent_difficulty}.pt') # Use models dir for loading opponent
    try:
        opponent.load(opponent_load_path)
        print(f"Loaded opponent agent: {opponent_difficulty} from {opponent_load_path}")
    except FileNotFoundError:
        print(f"Warning: Opponent agent file {opponent_load_path} not found. Using fresh opponent.")
        opponent = QLearningAgent(difficulty=opponent_difficulty)
    except Exception as e:
        print(f"Warning: Error loading opponent model from {opponent_load_path}: {e}. Using fresh opponent.")
        opponent = QLearningAgent(difficulty=opponent_difficulty)


    wins = 0
    total_score_diff = 0

    print(f"\nEvaluating {difficulty.capitalize()} agent against {opponent_difficulty.capitalize()} agent...")
    for _ in tqdm(range(num_games)):
        # Create a new game for evaluation
        eval_game = LiarsDiceGame(player_name="AgentEval", rounds_to_win=rounds_per_game)
        eval_game.player.name = f"AgentEval_{difficulty}_0" # Agent is player 0
        eval_game.opponent.name = f"AgentEval_{opponent_difficulty}_1" # Opponent is player 1
        agent_map = {eval_game.player: agent, eval_game.opponent: opponent}

        # Randomly decide who starts
        eval_game.last_round_winner = None
        eval_game.current_player = random.choice([eval_game.player, eval_game.opponent])

        eval_game.start_round()
        done = False

        while not done:
            state = eval_game.get_state()
            current_player_obj = eval_game.current_player
            acting_agent = agent_map[current_player_obj]

            valid_actions = eval_game.get_valid_actions()
            if not valid_actions:
                print("Warning: No valid actions during evaluation.")
                if eval_game.current_bet: action = (0, 0, True)
                else: break
            else:
                action = acting_agent.select_action(state, valid_actions) # Use agent's logic (no exploration needed if epsilon is low)

            if action is None:
                print("Warning: Agent returned None action during evaluation.")
                if eval_game.current_bet: action = (0, 0, True)
                else: break

            quantity, face, is_liar = action
            round_over_before_action = eval_game.is_round_over()
            action_successful = False

            if is_liar:
                action_successful = eval_game.liar(current_player_obj)
            else:
                action_successful = eval_game.place_bet(current_player_obj, quantity, face)

            if not action_successful:
                 print(f"Warning: Agent selected invalid action {action} during evaluation.")
                 if eval_game.current_bet: eval_game.liar(current_player_obj)
                 else: break

            # Check if round or game ended
            round_over_after_action = eval_game.is_round_over()
            done = eval_game.is_game_over()

            if round_over_after_action and not round_over_before_action:
                if not done:
                    eval_game.start_round()

        winner = eval_game.get_winner()
        if winner == eval_game.player: # Agent (player 0) won
            wins += 1
        scores = eval_game.get_score()
        total_score_diff += (scores['player'] - scores['opponent'])

    win_rate = wins / num_games
    avg_score = total_score_diff / num_games
    print(f"\nEvaluation Complete for {difficulty.capitalize()} Agent:")
    print(f"  Win Rate: {win_rate:.2f}")
    print(f"  Average Score Difference: {avg_score:.2f}")
    return win_rate, avg_score


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Train and evaluate Liar's Dice Q-learning agents.")
    parser.add_argument('--episodes', type=int, default=100000, 
                        help='Number of training episodes.')
    parser.add_argument('--eval_interval', type=int, default=250, 
                        help='Evaluate agents every N episodes.')
    parser.add_argument('--rounds', type=int, default=5,
                        help='Number of rounds needed to win a game.')
    parser.add_argument('--load_models', action='store_true',
                        help='Load existing models from the Models directory before training.')
    parser.add_argument('--eval_games', type=int, default=300,
                        help='Number of games to run for final evaluation.')

    args = parser.parse_args()

    print("Starting training...")
    print(f"  Episodes: {args.episodes}")
    print(f"  Evaluation Interval: {args.eval_interval}")
    print(f"  Rounds per Game: {args.rounds}")
    print(f"  Load Existing Models: {args.load_models}")

    # Train agents using parsed arguments
    train_agents(num_episodes=args.episodes,
                 eval_interval=args.eval_interval,
                 rounds_per_game=args.rounds,
                 load_existing_models=args.load_models)

    print("\nStarting final evaluation...")
    # Evaluate agents after training
    evaluate_agent(difficulty='easy', num_games=args.eval_games, rounds_per_game=args.rounds)
    evaluate_agent(difficulty='medium', num_games=args.eval_games, rounds_per_game=args.rounds)
    evaluate_agent(difficulty='hard', num_games=args.eval_games, rounds_per_game=args.rounds)

    print("\nScript finished.")