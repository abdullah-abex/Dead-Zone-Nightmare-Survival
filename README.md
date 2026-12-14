
# DEAD ZONE: NIGHTMARE SURVIVAL

### A 2D Zombie Survival Game Demonstrating Classical AI Search Algorithms

**Course:** Introduction to Artificial Intelligence  
**Language:** Python  
**Library:** Pygame  
**Project Type:** 2D Survival Game with AI Pathfinding

---

## About the Project

DEAD ZONE: NIGHTMARE SURVIVAL is a 2D top-down zombie survival game developed using Python and Pygame.

The game demonstrates four classical Artificial Intelligence search algorithms through four unique AI-controlled zombie hunters. Each hunter uses a different search strategy to navigate the map, detect the player, and find a path around obstacles.

The game combines AI pathfinding with player movement, shooting mechanics, health management, ammunition, mission objectives, and survival gameplay.

## AI Algorithms Implemented

| AI Hunter | Search Algorithm | Description |
|---|---|---|
| Abdullah | Depth-First Search (DFS) | Explores one branch deeply before backtracking. |
| Salim | Breadth-First Search (BFS) | Explores neighbouring cells level by level. |
| Hashim | Hill Climbing | Selects the neighbour closest to the target. |
| Zeeshan | A* Search | Uses movement cost and a heuristic to find a path. |

**Special Feature:** Hill Climbing uses BFS as a fallback when it cannot find a suitable path.

## Game Features

- 2D top-down zombie survival gameplay.
- Four AI-controlled zombie hunters.
- Four classical AI search algorithms.
- Grid-based map with buildings, roads, and obstacles.
- Intelligent enemy detection and pathfinding.
- Player health, ammunition, and scoring system.
- Shooting and auto-aim mechanics.
- Health and ammunition pickups.
- Flashlight and horror sound effects.
- Progressive difficulty and boss encounter.
- Mission-based gameplay and extraction objective.

## Technologies Used

- Python
- Pygame
- Heapq
- Collections (Deque)
- Math and Random modules

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/abdullah-abex/Dead-Zone-Nightmare-Survival.git
```

### 2. Open the Project Folder

```bash
cd Dead-Zone-Nightmare-Survival
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Game

```bash
python main.py
```

## Game Controls

| Key | Action |
|---|---|
| W / A / S / D | Move player |
| Left Mouse Click | Shoot |
| SPACE | Auto-aim at nearest living hunter |
| F | Toggle flashlight |
| TAB | Toggle AI information panel |
| P | Pause / Resume |
| ENTER | Start game |
| R / ESC | Restart after victory or defeat / Exit |

## Project Structure

```text
Dead-Zone-Nightmare-Survival/
│
├── main.py
├── settings.py
├── game_map.py
├── player.py
├── zombies.py
├── pathfinding.py
├── audio.py
├── menu.py
│
├── requirements.txt
├── README.md
├── .gitignore
│
└── DeadZoneGame_AI_Project_Report.docx
```

## Mission Objectives

The player must complete the following objectives:

1. Find the battery.
2. Activate the radio to begin the hunter encounters.
3. Defeat the four AI-controlled hunters.
4. Collect the keycard.
5. Reach the extraction point to complete the mission.

## Learning Outcomes

This project demonstrates:

- Practical implementation of classical AI search algorithms.
- Graph and grid-based problem representation.
- Pathfinding and obstacle avoidance.
- Differences between uninformed and informed search.
- Integration of AI algorithms into a playable game.
- Python programming and object-oriented design.

## Project Team

- Muhammad Zeeshan
- Muhammad Abdullah
- Hashim Akbar
- Salim Umer

**Course:** Introduction to Artificial Intelligence  
**Department:** Data Science  
**University:** Air University

---

## Project Scope

This project focuses on classical AI search and rule-based enemy behaviour. It does not use machine learning or train models from gameplay data.

**DEAD ZONE: NIGHTMARE SURVIVAL**

*Four Hunters. Four Algorithms. One City.*
