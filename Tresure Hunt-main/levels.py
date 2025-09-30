import pygame

def level1(window):
    # Your level 1 game logic here
    score = 0
    # Example loop (replace with your actual level logic)
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
        # Update game...
        running = False  # End after placeholder
        score = 10  # placeholder score
    return score

def level2(window):
    # Your level 2 game logic here
    score = 0
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
        # Update game...
        running = False
        score = 10
    return score
