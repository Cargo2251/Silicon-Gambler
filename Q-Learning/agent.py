import numpy as np
import torch
from typing import Dict, List, Tuple
from collections import defaultdict
import math

class QLearningAgent:
    def __init__(self, difficulty: str = 'easy', learning_rate: float = 0.1, discount_factor: float = 0.95):
        self.difficulty = difficulty
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.q_table = defaultdict(lambda: defaultdict(float))  # Q(s, a) for each state-action pair.
        self.epsilon = self._get_initial_epsilon()  # Exploration rate (epsilon).
        self.min_epsilon = 0.01
        self.epsilon_decay = 0.995
    
    def _get_initial_epsilon(self) -> float:
        if self.difficulty == 'easy':
            return 0.3
        elif self.difficulty == 'medium':
            return 0.2
        else:  # hard
            return 0.1
    
    def _state_to_key(self, state: Dict) -> str:  # Converts the current game state to a string key.
        if 'dice' not in state or 'current_player' not in state:
            return "invalid_state"

        # Calculate counts of each die face for the current player.
        own_dice_array = state['dice'][state['current_player']]
        own_dice_counts = tuple(np.count_nonzero(own_dice_array == i) for i in range(1, 7))

        last_bid = str(state.get('last_bet', None))
        game_stage = state.get('game_stage', '')

        # Use dice counts, last bid, and game stage to form the state key.
        return f"{own_dice_counts}_{last_bid}_{game_stage}"
    
    def _calculate_bid_probability(self, state: Dict, quantity: int, value: int) -> float:
        if 'dice' not in state or 'current_player' not in state:
            return 0.0

        own_dice = state['dice'][state['current_player']]
        matching_dice_count = sum(1 for die in own_dice if die == value)

        # Calculate total dice across all players
        if isinstance(state['dice'], dict):
             total_dice = sum(len(dice_arr) for dice_arr in state['dice'].values())
        elif isinstance(state['dice'], np.ndarray): 
             total_dice = len(state['dice'])
        else: 
             print("Warning: Unexpected dice format in state.")
             total_dice = 0 

        remaining_dice = total_dice - len(own_dice)  # Dice not held by the current player.
        needed_dice = max(0, quantity - matching_dice_count)  # Number of additional dice of 'value' needed from opponents.

        # If the player already has enough or more dice than the quantity bid, probability is 1.0.
        if needed_dice == 0:
             return 1.0

        # If the number of needed dice is more than the remaining dice in play, probability is 0.0.
        if needed_dice > remaining_dice:
             return 0.0

        # Calculate the probability of getting *at least* 'needed_dice' from the 'remaining_dice'.
        # Formula: P(X >= k) = sum(P(X=i) for i from k to n).
        # Formula: P(X=i) = C(n, i) * p^i * (1-p)^(n-i).
        p = 1/6  # Probability of any single die rolling the specific face value.
        prob_at_least_needed = 0.0
        for i in range(needed_dice, remaining_dice + 1):
            try:
                # Binomial coefficient: "n choose i".
                combinations = math.comb(remaining_dice, i)
                # Probability of exactly 'i' successes (matching dice).
                prob_exactly_i = combinations * (p ** i) * ((1 - p) ** (remaining_dice - i))
                prob_at_least_needed += prob_exactly_i
            except ValueError:
                 print(f"Math domain error in binomial calculation: n={remaining_dice}, k={i}")
                 return 0.0 

        return prob_at_least_needed

    def _get_bluff_factor(self) -> float:
        if self.difficulty == 'easy':
            return 0.1
        elif self.difficulty == 'medium':
            return 0.3
        else:  # hard
            return 0.5
    
    def select_action(self, state: Dict, valid_actions: List[Tuple[int, int, bool]]) -> Tuple[int, int, bool]:
        # Early return if there are no valid actions.
        if not valid_actions:
            return None
            
        if np.random.random() < self.epsilon:
            # Exploration phase with a strategic bias.
            if np.random.random() < self._get_bluff_factor():
                # Attempt a strategic bluff during exploration.
                bluff_actions = [a for a in valid_actions if not a[2]  # Action is not a challenge.
                               and not self._calculate_bid_probability(state, a[0], a[1])] # And it's a low probability bid.
                if bluff_actions:
                    return bluff_actions[np.random.randint(len(bluff_actions))]
            return valid_actions[np.random.randint(len(valid_actions))]
        
        # Exploitation phase: choose the best-known action.
        state_key = self._state_to_key(state)
        action_values = {str(action): self.q_table[state_key][str(action)]
                        for action in valid_actions}
        
        # Add a probability-based bonus for harder difficulty levels.
        if self.difficulty != 'easy':
            for action in valid_actions:
                if not action[2]:  # If the action is not a challenge.
                    prob = self._calculate_bid_probability(state, action[0], action[1])
                    action_values[str(action)] += prob * 0.1
        
        # Add strategic considerations for the end-game stage.
        if state.get('game_stage', '') == 'late':
            for action in valid_actions:
                if action[2]:  # If the action is a challenge.
                    # Increase the perceived value of challenges in the late game.
                    action_values[str(action)] += 0.2
        
        if not action_values:
            return valid_actions[np.random.randint(len(valid_actions))]
            
        best_action = max(action_values.items(), key=lambda x: x[1])[0]
        return eval(best_action)
    
    # Q-learning update rule: Q(s, a) <- Q(s, a) + α * [r + γ * max_a'(Q(s', a')) - Q(s, a)].
    def update(self, state: Dict, action: Tuple[int, int, bool], reward: float, next_state: Dict):
        state_key = self._state_to_key(state)
        next_state_key = self._state_to_key(next_state)

        # Get the maximum Q-value for the next state (s').
        next_q = max(self.q_table[next_state_key].values()) if self.q_table[next_state_key] else 0

        # Update the Q-value for the current state-action pair (s, a).
        current_q = self.q_table[state_key][str(action)]
        self.q_table[state_key][str(action)] = current_q + \
            self.learning_rate * (reward + self.discount_factor * next_q - current_q)

        # Decay the exploration rate (epsilon).
        self.epsilon = max(self.min_epsilon, self.epsilon * self.epsilon_decay)

    def get_q_value(self, state_key: str, action: Tuple[int, int, bool]) -> float:
        action_key = str(action) 
        return self.q_table.get(state_key, {}).get(action_key, 0.0)

    def save(self, filepath: str):
        # Convert the nested defaultdict to a regular dict for serialization.
        save_dict = {k: dict(v) for k, v in self.q_table.items()}
        torch.save(save_dict, filepath)
    
    def load(self, filepath: str):
        try:
            loaded_dict = torch.load(filepath)
            # Convert the loaded dictionary back to a nested defaultdict.
            self.q_table = defaultdict(lambda: defaultdict(float))
            for k, v in loaded_dict.items():
                self.q_table[k].update(v)
            print(f"Successfully loaded model from {filepath}")
        except Exception as e:
            print(f"Error loading model: {e}")
