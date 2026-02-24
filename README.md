# Silicon Gambler: A Liar's Dice AI

This project is a fully playable game of Liar's Dice built with Pygame. You can play against an Artificial Intelligence opponent that learns and improves its strategy through Q-learning, a reinforcement learning technique. The project includes the game itself, the AI agent, and a comprehensive training script to train the agent from scratch.
## Academic Achievement & Context

**Note for Reviewers:** This repository contains the finalized codebase for my Computer Science university dissertation, which achieved a **First-Class grade (75%)**. It represents the successful implementation of a Q-Learning model, curated here as a clean, stable release to demonstrate complex Python logic and environment management.
## Features

- **Graphical Game Interface:** A user-friendly GUI built with Pygame to play Liar's Dice.
- **Q-Learning AI:** A sophisticated AI opponent with three difficulty levels (Easy, Medium, Hard).
- **AI Training Module:** A powerful script (`train.py`) to train the agents through self-play over thousands of games.
- **Performance Analytics:** The training script generates plots to visualize the AI's learning progress, including win rates, score differences, and Q-value convergence.
- **Persistent Learning:** The AI's "brain" (its Q-table) can be saved to a file and loaded, allowing its training to be paused and resumed.

## Project Structure

The project is organized into several key files:

```
├── agent.py            # Main agent logic for playing Liar's Dice
├── buttons.py          # Buttons class for pygame
├── game.py             # Game environment for the agent
├── thegame.py          # UI and the game itself
├── train.py            # Training script for the AI
├── requirements.txt    # Python dependencies
```

## How to Run

Follow these steps to get the application running locally.

### 1. Prerequisites

- Python 3.13
- `pip` and `venv`

### 2. Clone the Repository

```bash
git clone <your-repository-url>
cd <repository-folder>
```

### 3. Set Up a Virtual Environment

It's highly recommended to use a virtual environment to keep project dependencies isolated.

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
.\venv\Scripts\activate
```

### 4. Install Dependencies

Install all the required packages from `requirements.txt`.
```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
python thegame.py
```
