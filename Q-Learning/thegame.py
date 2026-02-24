import pygame
from buttons import Button
from game import LiarsDiceGame
from agent import QLearningAgent
import time

pygame.init()

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SCREEN_TITLE = 'Silicon Gambler'
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(SCREEN_TITLE)
PLAYER_NAME = "You"

DIFFICULTY_LEVELS = {
    "Easy": {"rounds_to_win": 10, "model": "Models/agent_easy.pt"},
    "Medium": {"rounds_to_win": 15, "model": "Models/agent_medium.pt"},
    "Hard": {"rounds_to_win": 20, "model": "Models/agent_hard.pt"}
}

CURRENT_DIFFICULTY = "Medium"

BG_Main = pygame.image.load("Assets/Backgrounds/BG-MainV2.png")
BG_Main = pygame.transform.scale(BG_Main, (SCREEN_WIDTH, SCREEN_HEIGHT))
BG_Game = pygame.image.load("Assets/Backgrounds/BG-Game2.png")
BG_Game = pygame.transform.scale(BG_Game, (SCREEN_WIDTH, SCREEN_HEIGHT))

def get_font(size): # Function to get the font with the size specified
    return pygame.font.Font("Assets/anton.ttf", size)

def main_menu():
    pygame.display.set_caption('Liar Demo Main Menu')

    while True:
        SCREEN.blit(BG_Main, (0,0))

        PLAYER_MOUSE_POS = pygame.mouse.get_pos()

        LOGO_TEXT = pygame.image.load("Assets/Logo/LiarLogo3.png")
        LOGO_TEXT_RECT = LOGO_TEXT.get_rect(center = (SCREEN_WIDTH/2, 125))

        SCREEN.blit(LOGO_TEXT, LOGO_TEXT_RECT)

        PLAY_BUTTON = Button(
            pos = (SCREEN_WIDTH/2, 350),
            image_path = "Assets/ButtonsV2/Play-B.png",
            hover_image_path= "Assets/ButtonsV2/Play-B-H.png",
            scale = 0.6
        )

        OPTIONS_BUTTON = Button (
            pos = (SCREEN_WIDTH/2, 450),
            image_path = "Assets/ButtonsV2/Options-B.png",
            hover_image_path= "Assets/ButtonsV2/Options-B-H.png",
            scale = 0.6
        )

        QUIT_BUTTON = Button (
            pos = (SCREEN_WIDTH/2, 550),
            image_path = "Assets/ButtonsV2/Quit-B.png",
            hover_image_path= "Assets/ButtonsV2/Quit-B-H.png",
            scale = 0.6
        )

        for button in [PLAY_BUTTON, OPTIONS_BUTTON, QUIT_BUTTON]:
            button.colorChange(PLAYER_MOUSE_POS)
            button.update(SCREEN)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BUTTON.checkForAction(PLAYER_MOUSE_POS):
                    play()
                if OPTIONS_BUTTON.checkForAction(PLAYER_MOUSE_POS):
                    options_menu()
                if QUIT_BUTTON.checkForAction(PLAYER_MOUSE_POS):
                    pygame.quit()
                    return
        pygame.display.update()
           
def options_menu():
    
    pygame.display.set_caption('Liar Demo Options Menu')
    global PLAYER_NAME, CURRENT_DIFFICULTY
    input_active = False
    user_text = PLAYER_NAME

    while True:
        SCREEN.blit(BG_Main, (0,0))

        PLAYER_MOUSE_POS = pygame.mouse.get_pos()

        OPTIONS = pygame.image.load("Assets/UI/Options.png")
        OPTIONS_RECT = OPTIONS.get_rect(center = (SCREEN_WIDTH/2, 110))
        SCREEN.blit(OPTIONS, OPTIONS_RECT)

        USERNAME_TEXT = get_font(40).render("Username", True, (255, 255, 255))
        USERNAME_RECT = USERNAME_TEXT.get_rect(center = (SCREEN_WIDTH/2, 200))
        SCREEN.blit(USERNAME_TEXT, USERNAME_RECT)

        input_box = pygame.Rect(SCREEN_WIDTH/2 - 150, SCREEN_HEIGHT/2 - 125, 300, 85) 
        color = (0, 0, 0) if input_active else (100, 100, 100)

        MODEL_TEXT = get_font(40).render("Difficulty", True, (255, 255, 255))
        MODEL_RECT = MODEL_TEXT.get_rect(center = (SCREEN_WIDTH/2, 400))
        SCREEN.blit(MODEL_TEXT, MODEL_RECT)

        EASY_BUTTON = Button(
            pos=(SCREEN_WIDTH/2 - 200, 490),
            image_path="Assets/ButtonsV2/Easy-B.png",
            hover_image_path="Assets/ButtonsV2/Easy-B-H.png",
            scale=0.6
        )
        MEDIUM_BUTTON = Button(
            pos=(SCREEN_WIDTH/2, 490),
            image_path="Assets/ButtonsV2/Medium-B.png",
            hover_image_path="Assets/ButtonsV2/Medium-B-H.png",
            scale=0.6
        )
        HARD_BUTTON = Button(
            pos=(SCREEN_WIDTH/2 + 200, 490),
            image_path="Assets/ButtonsV2/Hard-B.png",
            hover_image_path="Assets/ButtonsV2/Hard-B-H.png",
            scale=0.6
        )

        BACK_BUTTON = Button(
            pos = (SCREEN_WIDTH/2, SCREEN_HEIGHT - 50),
            image_path = "Assets/ButtonsV2/Back-B.png",
            hover_image_path= "Assets/ButtonsV2/Back-B-H.png",
            scale = 0.6
        )

        # Display the currently selected difficulty
        DIFFICULTY_DISPLAY_TEXT = get_font(30).render(f"Difficulty selected: {CURRENT_DIFFICULTY}", True, (255, 255, 255))
        DIFFICULTY_DISPLAY_RECT = DIFFICULTY_DISPLAY_TEXT.get_rect(center=(SCREEN_WIDTH/2, 580))
        SCREEN.blit(DIFFICULTY_DISPLAY_TEXT, DIFFICULTY_DISPLAY_RECT)

        pygame.draw.rect(SCREEN, color, input_box, 2)
        text_surface = get_font(45).render(user_text, True, (255, 255, 255))
        SCREEN.blit(text_surface, (input_box.x + 10, input_box.y + 10))

        for button in [BACK_BUTTON,EASY_BUTTON, MEDIUM_BUTTON, HARD_BUTTON]:
            button.colorChange(PLAYER_MOUSE_POS)
            button.update(SCREEN)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                if BACK_BUTTON.checkForAction(PLAYER_MOUSE_POS):
                    PLAYER_NAME = user_text
                    main_menu()
                if EASY_BUTTON.checkForAction(PLAYER_MOUSE_POS):
                    CURRENT_DIFFICULTY = "Easy"
                    print(f"Difficulty set to: {CURRENT_DIFFICULTY}")
                if MEDIUM_BUTTON.checkForAction(PLAYER_MOUSE_POS):
                    CURRENT_DIFFICULTY = "Medium"
                    print(f"Difficulty set to: {CURRENT_DIFFICULTY}")
                if HARD_BUTTON.checkForAction(PLAYER_MOUSE_POS):
                    CURRENT_DIFFICULTY = "Hard"
                    print(f"Difficulty set to: {CURRENT_DIFFICULTY}")
                if input_box.collidepoint(event.pos):
                    input_active = True
                else:
                    input_active = False
            if event.type == pygame.KEYDOWN and input_active:
                if event.key == pygame.K_RETURN:
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    user_text = user_text[:-1]
                else:
                    if len(user_text) < 15:
                        user_text += event.unicode

        pygame.display.update()
    
def play():
    pygame.display.set_caption(f'Liar Demo Play - {CURRENT_DIFFICULTY}')

    difficulty_settings = DIFFICULTY_LEVELS[CURRENT_DIFFICULTY]
    rounds_to_win = difficulty_settings["rounds_to_win"]
    model_path = difficulty_settings["model"]

    game = LiarsDiceGame(PLAYER_NAME, rounds_to_win=rounds_to_win)
    model_ai = QLearningAgent(difficulty=CURRENT_DIFFICULTY.lower())

    try:
        model_ai.load(model_path)
        print(f"Loaded model: {model_path}")
    except Exception as e:
        print(f"Could not load model {model_path}: {e}. Using new agent.")

    game.start_round()
    # Force player to go first in the first round
    game.current_player = game.player
    
    selected_button = "quantity"
    quantity = 3
    face = 1
    
    # Animation variables
    rolling_animation = True
    animation_start_time = time.time()
    animation_duration = 1.5  # seconds

    # Loading Dice Images
    dice_images = []
    try:
        dice_images = [pygame.transform.scale(pygame.image.load(f"Assets/Dice/D{i}.png"), (80, 80)) for i in range(1, 7)]
        print("Dice images loaded successfully")
    except pygame.error as e:
        print(f"Error loading dice images: {e}")
    
    while True:
        SCREEN.blit(BG_Game, (0,0))
        
        # Game State / Checks Turns
        game_state = game.get_game_state()
        current_player = game_state[0] if game_state else None
        player_dice = game.player.dice  

         # Display Round Number and Player Score
        ROUND_TEXT = get_font(20).render(f"Round: {game.round_number}", True, (0, 0, 0))
        ROUND_TEXT_RECT = ROUND_TEXT.get_rect(center=(SCREEN_WIDTH - 150, 50)) 
        SCREEN.blit(ROUND_TEXT, ROUND_TEXT_RECT)

        SCORE_TEXT = get_font(20).render(f"Wins - You: {game.player_score}/{rounds_to_win} Baba: {game.opponent_score}/{rounds_to_win}", True, (0, 0, 0))
        SCORE_TEXT_RECT = SCORE_TEXT.get_rect(center=(SCREEN_WIDTH - 150, 80)) 
        SCREEN.blit(SCORE_TEXT, SCORE_TEXT_RECT)

        current_bet = game_state[2]
        if current_bet:
            better_name = current_bet[0].name if hasattr(current_bet[0], 'name') else "You"
            bet_text = f"Current bet: {better_name} bet {current_bet[1]} {current_bet[2]}'s"
        else:
            bet_text = "No current bet"

        BET_TEXT = get_font(20).render(bet_text, True, (0, 0, 0))
        BET_TEXT_RECT = BET_TEXT.get_rect(center=(150, 50)) # Adjusted coordinates (moved left, aligned with Round)
        SCREEN.blit(BET_TEXT, BET_TEXT_RECT)

        # Current Player Display (Top-left)
        CURRENT_PLAYER_TEXT = f"Current Player: {current_player.name}" if current_player else "Waiting..."
        PLAYER_TEXT = get_font(20).render(CURRENT_PLAYER_TEXT, True, (0, 0, 0))
        PLAYER_TEXT_RECT = PLAYER_TEXT.get_rect(center=(150, 80)) # Adjusted coordinates (moved left, aligned with Score)
        SCREEN.blit(PLAYER_TEXT, PLAYER_TEXT_RECT)

        BAR_UI = pygame.image.load("Assets/UI/Bar-UI2.png")
        BAR_UI_RECT = BAR_UI.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT - 100))
        SCREEN.blit(BAR_UI, BAR_UI_RECT)

        # Direct Dice Rendering
        for i, die_value in enumerate(player_dice):
            die_image = dice_images[die_value - 1]
            die_rect = die_image.get_rect(center=(SCREEN_WIDTH/2 - 200 + i * 100, 555))
            SCREEN.blit(die_image, die_rect)

        # Buttons - rearranged from left to right
        BETTING_BUTTON = Button(
            pos = (SCREEN_WIDTH/2 - 550, SCREEN_HEIGHT - 55),  
            image_path = "Assets/ButtonsV2/Bet-Button.png",
            hover_image_path= "Assets/ButtonsV2/Bet-Button-H.png",
            scale = 0.9
        )

        ADDONE_BUTTON = Button(
            pos = (SCREEN_WIDTH/2 - 370, SCREEN_HEIGHT - 55),  
            image_path = "Assets/ButtonsV2/Add-Button.png",
            hover_image_path= "Assets/ButtonsV2/Add-Button-H.png",
            scale = 0.9
        )

        LIAR_BUTTON = Button(
            pos = (SCREEN_WIDTH/2, SCREEN_HEIGHT - 55),  
            image_path = "Assets/ButtonsV2/Liar-Button.png",
            hover_image_path= "Assets/ButtonsV2/Liar-Button-H.png",
            scale = 0.9
        )

        HIGHER_BUTTON = Button(
            pos = (SCREEN_WIDTH/2 + 240, SCREEN_HEIGHT - 55),  
            image_path = "Assets/ButtonsV2/Arrow-Up.png",
            hover_image_path = "Assets/ButtonsV2/Arrow-Up-H.png",
            scale = 0.4
        )

        SELECTOR = pygame.image.load("Assets/Buttons/Selector-Button.png")
        SELECTOR_RECT = SELECTOR.get_rect(center=(SCREEN_WIDTH - 265, SCREEN_HEIGHT - 55))
        SCREEN.blit(SELECTOR, SELECTOR_RECT)

        LOWER_BUTTON = Button(
            pos = (SCREEN_WIDTH/2 + 505, SCREEN_HEIGHT - 55),  
            image_path = "Assets/ButtonsV2/Arrow-Down.png",
            hover_image_path= "Assets/ButtonsV2/Arrow-Down-H.png",
            scale = 0.4
        )

        TIPS = pygame.image.load("Assets/UI/Tips.png")
        TIPS_RECT = TIPS.get_rect(center=(SCREEN_WIDTH/2 + 635, SCREEN_HEIGHT))
        TIPS_SCALE = pygame.transform.scale(TIPS, (58, 58))
        SCREEN.blit(TIPS_SCALE, TIPS_RECT)

        quantity_text = get_font(50).render(str(quantity), True, (0, 0, 0))
        face_text = get_font(50).render(str(face), True, (0, 0, 0))
        
        quantity_text_rect = quantity_text.get_rect(center=(SCREEN_WIDTH/2 + 325, SCREEN_HEIGHT - 55))
        face_text_rect = face_text.get_rect(center=(SCREEN_WIDTH/2 + 425, SCREEN_HEIGHT - 55))

        # Padding for Selected Value
        quantity_padding = 15
        
        # Calculate dimensions to square shape
        text_size = max(quantity_text_rect.width, quantity_text_rect.height)
        square_size = text_size * 0.7 
        
        quantity_highlight_rect = pygame.Rect(
            quantity_text_rect.centerx - square_size/2, 
            quantity_text_rect.centery - square_size/2,  
            square_size, 
            square_size   
        )
        
        face_highlight_rect = pygame.Rect(
            face_text_rect.centerx - square_size/2,  
            face_text_rect.centery - square_size/2,
            square_size,  
            square_size  
        )

        # Highlight selected value
        if selected_button == "quantity":
            pygame.draw.rect(SCREEN, (10, 10, 10), quantity_highlight_rect, 2)
        else:
            pygame.draw.rect(SCREEN, (10, 10, 10), face_highlight_rect, 2)
        
        SCREEN.blit(quantity_text, quantity_text_rect)
        SCREEN.blit(face_text, face_text_rect)

        # Check if the game is over
        if game.is_game_over():
            while True:
                SCREEN.blit(BG_Main, (0,0))
                
                winner = game.get_winner()
                if winner:
                    winner_text = f"{winner.name} wins!"
                else:
                    winner_text = "It's a draw!"
                
                # Display winner text
                WINNER_TEXT = get_font(50).render(winner_text, True, (255, 255, 255))
                WINNER_TEXT_RECT = WINNER_TEXT.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 100))
                SCREEN.blit(WINNER_TEXT, WINNER_TEXT_RECT)

                PLAY_AGAIN_BUTTON = Button(
                    pos = (SCREEN_WIDTH/2 - 200, SCREEN_HEIGHT - 50),
                    image_path = "Assets/ButtonsV2/Rematch-B.png",
                    hover_image_path= "Assets/ButtonsV2/Rematch-B-H.png",
                    scale = 0.8
                )

                EXIT_BUTTON = Button(
                    pos = (SCREEN_WIDTH/2 + 200, SCREEN_HEIGHT - 50),
                    image_path = "Assets/ButtonsV2/Exit-B.png",
                    hover_image_path= "Assets/ButtonsV2/Exit-B-H.png",
                    scale = 0.8
                )

                MOUSE_POS = pygame.mouse.get_pos()
                
                for button in [PLAY_AGAIN_BUTTON, EXIT_BUTTON]:
                    button.colorChange(MOUSE_POS)
                    button.update(SCREEN)

                pygame.display.flip()

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if PLAY_AGAIN_BUTTON.checkForAction(MOUSE_POS):
                            play()
                            return
                        if EXIT_BUTTON.checkForAction(MOUSE_POS):
                            main_menu()
                            return

            pygame.display.flip()  

        # Regular game buttons
        MOUSE_POS = pygame.mouse.get_pos()      
        for button in [HIGHER_BUTTON, LOWER_BUTTON, BETTING_BUTTON, LIAR_BUTTON, ADDONE_BUTTON]:
            button.colorChange(MOUSE_POS)
            button.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

            if event.type == pygame.MOUSEBUTTONDOWN:
                if quantity_text_rect.collidepoint(MOUSE_POS):
                    selected_button = "quantity"
                elif face_text_rect.collidepoint(MOUSE_POS):
                    selected_button = "face"

            # Button Click Interactions
            if event.type == pygame.MOUSEBUTTONDOWN:
                if HIGHER_BUTTON.checkForAction(MOUSE_POS): 
                    if selected_button == "quantity":
                        quantity = min(quantity + 1, 6)
                        print(f"Higher button clicked. Quantity: {quantity}")
                    elif selected_button == "face":
                        face = min(face + 1, 6)
                        print(f"Higher button clicked. Face: {face}")
                if LOWER_BUTTON.checkForAction(MOUSE_POS):
                    if selected_button == "quantity":
                        quantity = max(quantity - 1, 1)   
                        print(f"Lower Button clicked. Quantity: {quantity}")
                    elif selected_button == "face":
                        face = max(face - 1, 1)
                        print(f"Lower button clicked. Face: {face}")
                if BETTING_BUTTON.checkForAction(MOUSE_POS):
                    print("BET button clicked")
                    # Player makes a bet 
                    if game.place_bet(game.player, quantity, face):
                        print("Bet placed successfully")
                        # AI's Turn 
                        if not game.is_game_over():
                            current_state = game.get_state()
                            valid_actions = game.get_valid_actions()
                            ai_action = model_ai.select_action(current_state, valid_actions)

                            if ai_action:
                                if ai_action[2]: # AI calls Liar
                                    print("AI calls Liar")
                                    game.liar(game.opponent) 
                                    
                                    AI_ACTION_TEXT = get_font(20).render("Baba calls Liar!", True, (0, 0, 0))
                                    AI_ACTION_RECT = AI_ACTION_TEXT.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2)) # Adjusted y-coordinate to center line
                                    SCREEN.blit(AI_ACTION_TEXT, AI_ACTION_RECT)
                                    pygame.display.flip()
                                    pygame.time.wait(1500)

                                    show_round_results(game, SCREEN, dice_images) 

                                    if not game.is_game_over(): # Check if game ended after liar call
                                        game.start_round()
                                        quantity = 3 
                                        face = 1
                                        rolling_animation = True
                                        animation_start_time = time.time()
                                    
                                    if game.current_player == game.opponent and not game.is_game_over():
                                        pygame.time.wait(500)
                                        current_state = game.get_state()
                                        valid_actions = game.get_valid_actions()
                                        ai_action_next = model_ai.select_action(current_state, valid_actions)
                                        if ai_action_next and not ai_action_next[2]: # AI must bet first
                                            print(f"AI attempts to start round with bet: {ai_action_next[0]} {ai_action_next[1]}'s")
                                            if game.place_bet(game.opponent, ai_action_next[0], ai_action_next[1]):
                                                print(f"AI successfully started round with bet: {ai_action_next[0]} {ai_action_next[1]}'s")
                                                AI_ACTION_TEXT = get_font(20).render(
                                                    f"Baba bets {ai_action_next[0]} {ai_action_next[1]}'s",
                                                    True, (0, 0, 0)
                                                )
                                                AI_ACTION_RECT = AI_ACTION_TEXT.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2)) # Adjusted y-coordinate to center line
                                                SCREEN.blit(AI_ACTION_TEXT, AI_ACTION_RECT)
                                                pygame.display.flip()
                                                pygame.time.wait(1500)
                                            else:
                                                print(f"Error: AI failed to place its starting bet ({ai_action_next[0]} {ai_action_next[1]}'s). This might indicate an issue with valid actions or game state.")
                                        elif ai_action_next and ai_action_next[2]:
                                             print("Error: AI tried to call liar at start of round.")

                                        elif not ai_action_next:
                                             print("Error: AI could not determine a valid action at the start of the round.")

                                elif not ai_action[2]: # AI makes a bet
                                    print(f"AI attempts to bet: {ai_action[0]} {ai_action[1]}'s")
                                    if game.place_bet(game.opponent, ai_action[0], ai_action[1]):
                                        print(f"AI successfully bet: {ai_action[0]} {ai_action[1]}'s")
                                        AI_ACTION_TEXT = get_font(20).render(
                                            f"Baba bets {ai_action[0]} {ai_action[1]}'s",
                                            True, (0, 0, 0)
                                        )
                                        AI_ACTION_RECT = AI_ACTION_TEXT.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2)) # Adjusted y-coordinate to center line
                                        SCREEN.blit(AI_ACTION_TEXT, AI_ACTION_RECT)
                                        pygame.display.flip()
                                        pygame.time.wait(1500)
                                    else:
                                        # AI chose an invalid bet. This points to issues in select_action or get_valid_actions.
                                        print(f"Error: AI attempted an invalid bet ({ai_action[0]} {ai_action[1]}'s). Current bet: {game.current_bet}. Total dice: {len(game.player.dice) + len(game.opponent.dice)}")
                            elif not game.is_game_over(): # Ensure game hasn't ended before checking AI action
                                print("Error: AI could not determine a valid action.")


                if LIAR_BUTTON.checkForAction(MOUSE_POS):
                    print("LIAR button clicked")
                    # Player calls Liar
                    if game.current_bet: 
                        game.liar(game.player) 

                        # Display player action text
                        LIAR_TEXT = get_font(20).render("You call Liar!", True, (0, 0, 0))
                        LIAR_TEXT_RECT = LIAR_TEXT.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2)) 
                        SCREEN.blit(LIAR_TEXT, LIAR_TEXT_RECT)
                        pygame.display.flip()
                        pygame.time.wait(1500)

                        show_round_results(game, SCREEN, dice_images)

                        if not game.is_game_over():
                            game.start_round()
                            quantity = 3 
                            face = 1
                            rolling_animation = True
                            animation_start_time = time.time()

                            # AI's Turn if it starts the next round 
                            if game.current_player == game.opponent and not game.is_game_over():
                                pygame.time.wait(500)
                                current_state = game.get_state()
                                valid_actions = game.get_valid_actions()
                                ai_action = model_ai.select_action(current_state, valid_actions)
                                if ai_action and not ai_action[2]: # AI must bet first
                                    print(f"AI starts round with bet: {ai_action[0]} {ai_action[1]}'s")
                                    game.place_bet(game.opponent, ai_action[0], ai_action[1])
                                    
                                    AI_ACTION_TEXT = get_font(20).render(
                                        f"Baba bets {ai_action[0]} {ai_action[1]}'s",
                                        True, (0, 0, 0)
                                    )
                                    AI_ACTION_RECT = AI_ACTION_TEXT.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2)) 
                                    SCREEN.blit(AI_ACTION_TEXT, AI_ACTION_RECT)
                                    pygame.display.flip()
                                    pygame.time.wait(1500)
                                elif ai_action and ai_action[2]:
                                     print("Error: AI tried to call liar at start of round.")
                            # Handle case where AI has no valid first move 
                            elif not ai_action:
                                 print("Error: AI could not determine a valid action at the start of the round.")

        current_time = time.time()
        if rolling_animation and current_time - animation_start_time < animation_duration:
            # During animation, show random dice faces
            for i in range(len(player_dice)):
                random_face = ((int(current_time * 20) + i) % 6) + 1
                die_image = dice_images[random_face - 1]
                die_rect = die_image.get_rect(center=(SCREEN_WIDTH/2 - 200 + i * 100, 555))
                SCREEN.blit(die_image, die_rect)
        else:
            rolling_animation = False
            # Normal dice rendering
            for i, die_value in enumerate(player_dice):
                die_image = dice_images[die_value - 1]
                die_rect = die_image.get_rect(center=(SCREEN_WIDTH/2 - 200 + i * 100, 555))
                SCREEN.blit(die_image, die_rect)

        pygame.display.flip()

def show_round_results(game, screen, dice_images):
    # Create a semi-transparent overlay
    OVERLAY = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    OVERLAY.fill((180, 180, 180))
    OVERLAY.set_alpha(160)  
    SCREEN.blit(OVERLAY, (0, 0))
    
    # Add subtle highlight gradient for glass effect
    highlight = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT//3))
    highlight.fill((255, 255, 255))
    highlight.set_alpha(15)  
    SCREEN.blit(highlight, (0, 0))
    
    # Use the game's last_bet
    last_bet = game.last_bet
    
    if last_bet and isinstance(last_bet, tuple) and len(last_bet) >= 3:
        better, bet_quantity, bet_face = last_bet
        total_matching = sum(1 for die in game.player.dice + game.opponent.dice if die == bet_face)
        
        # Show who made the bet
        BETTER_TEXT = get_font(30).render(f"{better.name} bet {bet_quantity} {bet_face}'s", True, (255, 255, 255))
        BETTER_TEXT_RECT = BETTER_TEXT.get_rect(center=(SCREEN_WIDTH/2, 60))
        SCREEN.blit(BETTER_TEXT, BETTER_TEXT_RECT)
        
        # Show the actual count
        COUNT_TEXT = get_font(40).render(f"Found: {total_matching}", True, (255, 255, 255))
        COUNT_TEXT_RECT = COUNT_TEXT.get_rect(center=(SCREEN_WIDTH/2, 110))
        SCREEN.blit(COUNT_TEXT, COUNT_TEXT_RECT)
        
        # Show who was right (based on is_active status)
        if total_matching >= bet_quantity:
            result_text = f"{better.name} was right!"
            color = (0, 255, 0)  # Green for truth
        else:
            result_text = f"{better.name} was lying!"
            color = (255, 0, 0)  # Red for lie
            
        RESULT_TEXT = get_font(45).render(result_text, True, color)
        RESULT_TEXT_RECT = RESULT_TEXT.get_rect(center=(SCREEN_WIDTH/2, 160))
        SCREEN.blit(RESULT_TEXT, RESULT_TEXT_RECT)

    # Center positions calculation
    player_start_x = SCREEN_WIDTH/2 - (len(game.player.dice) * 100) / 2
    opponent_start_x = SCREEN_WIDTH/2 - (len(game.opponent.dice) * 100) / 2
    
    def highlight_die(die_pos, die_image, is_matching, is_player):
        # Helper function to handle die highlighting
        if is_matching:
            # Create glow effect
            glow_size = 100
            glow_surface = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
            glow_color = (0, 255, 0, 128) if is_player else (255, 215, 0, 128)
            border_color = (0, 255, 0) if is_player else (255, 215, 0)

            pygame.draw.circle(glow_surface, glow_color, (glow_size//2, glow_size//2), glow_size//2)
            screen.blit(glow_surface, (die_pos[0] - 10, die_pos[1] - 10))

            screen.blit(die_image, die_pos)
            
            pygame.draw.rect(screen, border_color, (die_pos[0]-2, die_pos[1]-2, 84, 84), 2)
        else:
            screen.blit(die_image, die_pos)

    # Display player dice
    PLAYER_TEXT = get_font(30).render(f"{game.player.name}'s dice:", True, (255, 255, 255))
    SCREEN.blit(PLAYER_TEXT, (SCREEN_WIDTH/2 - PLAYER_TEXT.get_width()/2, SCREEN_HEIGHT/2 - 150))
    
    for i, die_value in enumerate(game.player.dice):
        die_image = dice_images[die_value - 1]
        die_pos = (player_start_x + i * 100, SCREEN_HEIGHT/2 - 100)
        is_matching = die_value == bet_face if 'bet_face' in locals() else False
        highlight_die(die_pos, die_image, is_matching, True)

    # Display opponent dice
    OPPONENT_TEXT = get_font(30).render(f"{game.opponent.name}'s dice:", True, (255, 255, 255))
    SCREEN.blit(OPPONENT_TEXT, (SCREEN_WIDTH/2 - OPPONENT_TEXT.get_width()/2, SCREEN_HEIGHT/2 + 50))
    
    for i, die_value in enumerate(game.opponent.dice):
        die_image = dice_images[die_value - 1]
        die_pos = (opponent_start_x + i * 100, SCREEN_HEIGHT/2 + 100)
        is_matching = die_value == bet_face if 'bet_face' in locals() else False
        highlight_die(die_pos, die_image, is_matching, False)

    CONTINUE_TEXT = get_font(20).render("Click to continue...", True, (255, 255, 255))
    SCREEN.blit(CONTINUE_TEXT, (SCREEN_WIDTH/2 - CONTINUE_TEXT.get_width()/2, SCREEN_HEIGHT - 150))
    pygame.display.flip()    
    
    # Wait for user click
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.MOUSEBUTTONDOWN: 
                waiting = False

main_menu()
