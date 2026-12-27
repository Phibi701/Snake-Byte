SNAKE BYTE - C++ DATA STRUCTURES GAME

Files:
- game_backend.cpp: C++ linked list and binary search tree backend
- snake_game.py: Tkinter graphical game

Requirements: Python 3, Tkinter, and g++ compiler.

Compile (Command Prompt opened in this folder):
    g++ game_backend.cpp -o snake_backend.exe

Run:
    python snake_game.py

Keep snake_backend.exe and snake_game.py in the same folder.
The game creates scores.txt automatically to save scores.

Data structures:
- Linked List stores the snake body and checks self-collision.
- Binary Search Tree stores scores; inorder traversal builds the leaderboard.
