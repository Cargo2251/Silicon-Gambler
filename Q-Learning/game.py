import random
import logging
import numpy as np
from typing import Dict, List, Tuple

# Class to represent a player in the game
class Player: 
    def __init__(self, name): 
        self.name = name
        self.initial_dice_count = 5
        self.dice = [random.randint(1, 6) for _ in range(self.initial_dice_count)]

    def roll_dice(self):
        self.dice = [random.randint(1, 6) for _ in range(self.initial_dice_count)] 

    def __str__(self):
        return f"{self.name}: {self.dice}"

# Main Game Logic
class LiarsDiceGame:
    def __init__(self, player_name, rounds_to_win: int = 10): 
        self.player = Player(player_name)
        self.opponent = Player("Baba")
        self.current_player = self.player
        self.current_bet = None
        self.last_bet = None
        self.last_action = None
        self.round_number = 0
        self.player_score = 0
        self.opponent_score = 0 
        self.rounds_to_win = rounds_to_win 
        self.last_round_winner = None
        self.dice_faces = 6

    def start_round(self):
        # Determine who starts based on the last round winner
        if self.last_round_winner:
             self.current_player = self.last_round_winner
        else:
             # Player starts the very first round (or choose randomly)
             self.current_player = self.player 

        self.player.roll_dice()
        self.opponent.roll_dice()
        self.round_number += 1
        self.current_bet = None 
        self.last_bet = None 
        self.last_action = None 
        logging.debug(f"--- Round {self.round_number} Start ---")
        logging.debug(f"Starting Player: {self.current_player.name}")
        logging.debug(self.player)
        logging.debug(self.opponent)

    # Function to place a bet
    def place_bet(self, player, quantity, face):
        if player != self.current_player:
            logging.debug("Not your turn!")
            return False

        total_dice = len(self.player.dice) + len(self.opponent.dice)
        if quantity > total_dice:
             logging.debug(f"Invalid bet. Quantity ({quantity}) cannot exceed total dice ({total_dice}).")
             return False

        if self.current_bet is None:
            if quantity < 3:
                logging.debug("The first bet must have a quantity of at least 3.")
                return False
        else:
            current_quantity, current_face = self.current_bet[1], self.current_bet[2]
            if quantity < current_quantity or (quantity == current_quantity and face <= current_face):
                logging.debug("Invalid bet. New bet must be higher.")
                return False
        
        self.current_bet = (player, quantity, face)
        self.current_player = self.opponent if player == self.player else self.player
        self.last_action = "bet"  
        return True

    def liar(self, player):
        if player != self.current_player:
            logging.debug("Not your turn!")
            return False
            
        if not self.current_bet:
            logging.info("No bet to call a lie on.")
            return False

        self.last_action = "liar"
        self.last_bet = self.current_bet
        better, quantity, face = self.current_bet
        total = sum(die == face for p in [self.player, self.opponent] for die in p.dice)
        
        logging.debug(f"{player.name} calls liar on bet: {quantity} {face}'s. Total count: {total}")

        if total < quantity:
            logging.debug("Bet was a lie. Caller wins the round.")
            if player == self.player:
                self.player_score += 1
                self.last_round_winner = self.player
            else: # player == self.opponent
                self.opponent_score += 1
                self.last_round_winner = self.opponent
        else: # Bet was true, caller (player) loses the round, better wins
            logging.debug("Bet was true. Better wins the round.")
            if better == self.player:
                self.player_score += 1
                self.last_round_winner = self.player
            else: # better == self.opponent
                self.opponent_score += 1
                self.last_round_winner = self.opponent

        logging.debug(f"Score: You {self.player_score}, Baba {self.opponent_score}")
        self.current_bet = None # Round ends, reset bet
        return True

    def is_game_over(self):
        # Game is over if either player reaches the required score
        return self.player_score >= self.rounds_to_win or self.opponent_score >= self.rounds_to_win

    def get_winner(self):
        # Return the player who reached the score first
        if self.player_score >= self.rounds_to_win:
            return self.player
        elif self.opponent_score >= self.rounds_to_win:
            return self.opponent
        return None # Game not over yet

    def is_round_over(self):
        # Round is over only when a liar call has been made
        return self.last_action == "liar"

    # Function to get the current game state for the UI
    def get_game_state(self):
        bet_to_return = self.current_bet if self.current_bet is not None else self.last_bet
        return (self.current_player, self.opponent if self.current_player == self.player else self.player, bet_to_return, self.round_number)
    
    # Function to get the current information set for the AI
    def get_info_set(self):
        # Get the state dictionary
        state_dict = self.get_state()
        
        # Extract needed information
        current_player_idx = state_dict['current_player']
        own_dice = state_dict['dice'][current_player_idx]
        current_dice_str = ''.join(map(str, own_dice))
        current_bet_str = str(state_dict['current_bet']) if state_dict['current_bet'] else "None"
        
        # Calculate dice counts
        player_dice_count = len(state_dict['dice'][0])
        opponent_dice_count = len(state_dict['dice'][1])

        # Add game stage information based on round number
        early_threshold = self.rounds_to_win * 0.3
        mid_threshold = self.rounds_to_win * 0.7
        if self.round_number <= early_threshold:
            game_stage = "early"
        elif self.round_number <= mid_threshold:
            game_stage = "mid"
        else:
            game_stage = "late"

        return f"{current_dice_str}-{current_bet_str}-{player_dice_count}-{opponent_dice_count}-{game_stage}"
    
    # Function to handle the player's turn
    def player_turn(self):
        if not self.player.is_active:
            return
    
        if self.current_bet is None:
            quantity = int(input("Enter the quantity of dice: "))
            face = int(input("Enter the face value of dice: "))
            self.place_bet(self.player, quantity, face)
        else:
            action = input("Do you want to 'bet' or 'liar'? ").strip().lower()
            if action == "liar":
                self.liar(self.player)
            elif action == "bet":
                quantity = int(input("Enter the quantity of dice: "))
                face = int(input("Enter the face value of dice: "))
                self.place_bet(self.player, quantity, face)

    # Add method to get current score
    def get_score(self):
        return {
            "player": self.player_score,
            "opponent": self.opponent_score,
            "player_dice": len(self.player.dice),
            "opponent_dice": len(self.opponent.dice)
        }

    def check_last_bet(self):
        if not self.last_bet:
            return False
            
        better, quantity, face = self.last_bet
        total = sum(die == face for p in [self.player, self.opponent] for die in p.dice)
        
        # Return True if the bet was a lie (caller was right)
        return total < quantity
        
    def get_state(self) -> Dict:
        # Create numpy arrays for dice
        player_dice = np.array(self.player.dice)
        opponent_dice = np.array(self.opponent.dice)
        
        # Determine current player index (0 for player, 1 for opponent)
        current_player_idx = 0 if self.current_player == self.player else 1
        
        # Convert current bet to format
        current_bet = None
        if self.current_bet:
            better, quantity, face = self.current_bet
            better_idx = 0 if better == self.player else 1
            current_bet = (better_idx, quantity, face)
        
        # Convert last bet to format
        last_bet = None
        if self.last_bet:
            better, quantity, face = self.last_bet
            better_idx = 0 if better == self.player else 1
            last_bet = (better_idx, quantity, face)
        
        # Create dice structure compatible with agent
        dice = {0: np.array(self.player.dice), 1: np.array(self.opponent.dice)}

        # Calculate game stage based on round number
        early_threshold = self.rounds_to_win * 0.3
        mid_threshold = self.rounds_to_win * 0.7
        if self.round_number <= early_threshold:
            game_stage = "early"
        elif self.round_number <= mid_threshold:
            game_stage = "mid"
        else:
            game_stage = "late"

        # Determine current player index
        current_player_idx = 0 if self.current_player == self.player else 1

        # Format bets
        formatted_current_bet = None
        if self.current_bet:
             better, quantity, face = self.current_bet
             better_idx = 0 if better == self.player else 1
             formatted_current_bet = (better_idx, quantity, face)

        formatted_last_bet = None
        if self.last_bet:
             better, quantity, face = self.last_bet
             better_idx = 0 if better == self.player else 1
             formatted_last_bet = (better_idx, quantity, face)

        return {
            'dice': dice,
            'current_player': current_player_idx,
            'current_bet': formatted_current_bet,
            'last_bet': formatted_last_bet,
            'round_number': self.round_number,
            'game_over': self.is_game_over(), 
            'game_stage': game_stage,
            'scores': (self.player_score, self.opponent_score),
            'rounds_to_win': self.rounds_to_win 
        }
    
    def get_valid_actions(self) -> List[Tuple[int, int, bool]]:
        valid_actions = []
        total_dice = len(self.player.dice) + len(self.opponent.dice) # Calculate total dice

        # If there's a current bet, can always call liar
        if self.current_bet is not None:
            valid_actions.append((0, 0, True))  # Liar action

            current_quantity, current_face = self.current_bet[1], self.current_bet[2]
            
            # Add valid betting actions
            total_dice = len(self.player.dice) + len(self.opponent.dice)
            for quantity in range(current_quantity, total_dice + 1):
                for face in range(1, 7):
                    # Skip invalid combinations
                    if quantity < current_quantity or (quantity == current_quantity and face <= current_face):
                        continue
                    valid_actions.append((quantity, face, False))
        else:
            # First bet of the round (up to total_dice)
            # The loop range already goes up to total_dice + 1, so it includes total_dice
            for quantity in range(3, total_dice + 1): # Start from 3 for first bet
                for face in range(1, 7):
                    valid_actions.append((quantity, face, False))

        return valid_actions

