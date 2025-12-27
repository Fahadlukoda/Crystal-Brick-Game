BRICK BREAKER GAME

IMPLEMENTED REQUIREMENTS:
1. GAME ARCHITECTURE 
   - Modular structure with clear separation
   - Scoring system with high score persistence
   - Game states (menu, gameplay, pause, game over, win)
   - Maintainable and extensible design

2. UI DESIGN 
   - Start menu with Play/Instructions/Quit
   - HUD showing lives, score, remaining bricks, level
   - Game over and win screens with restart options
   - Consistent color scheme and fonts

3. MECHANICS 
   - Paddle movement with keyboard input
   - Ball physics with realistic bouncing
   - Collision detection (walls, paddle, bricks)
   - Scoring: 100/250/500 points per brick type

4. NARRATIVES 
   - "Crystal Defender" storyline
   - Protecting Crystal Spire from Chaos Orb
   - Narrative influences visual design (crystal theme)

5. RULES 
   - Controls: Arrow keys/AD (move), SPACE (launch), P (pause), ESC (quit)
   - Lose life when ball falls below paddle
   - Win by breaking all bricks
   - Different brick types with different properties

6. RISKS 
   - Increasing ball speed progression
   - Multi-hit bricks (2-3 hits required)
   - Limited lives (3 lives total)
   - Balanced difficulty curve

7. GAME PROGRESSION 
   - Level system (displays current level)
   - Increasing difficulty
   - Score and high score tracking

8. TESTING & FEEDBACK 
   - Visual feedback: Particle effects, color changes, hit indicators
   - Sound feedback: Different sounds for brick break, paddle hit, game over, win
   - Bug-free mechanics and collisions
   - Smooth gameplay at 60 FPS

EXTRA FEATURES (Beyond requirements):
- Particle effects for visual feedback
- Ball trail effect
- Sound system with toggle (M key)
- High score persistence across sessions
- Professional UI with hover effects

CONTROLS:
- LEFT/RIGHT or A/D: Move paddle
- SPACE: Launch ball (when stuck) / Start game
- P: Pause/Unpause game
- ESC: Quit to main menu
- M: Toggle sound on/off

HOW TO RUN:
1. Ensure Python 3.6+ and PyGame are installed
2. Run: python brick_breaker.py
3. The game will generate sounds automatically if audio is available


TESTING NOTES:
- All collisions tested and working correctly
- Scoring system verified for all brick types
- Game states transition smoothly
- No known bugs or issues
- Performance optimized for 60 FPS

PRESENTED BY: FAHAD LUKODA (VU-BSF-2411-1434-DAY)
              WITTY SHALUAH NAMUGERWA (VU-BSF-2311-0649-DAY)
MODULE: Computer Game Development