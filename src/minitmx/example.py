# import pygame
# import main

# pygame.init()
# window = pygame.display.set_mode((1000, 1000))
# clock = pygame.time.Clock()
# pygameSurface = main.main()
# pygameSurface.get_rect()

# run = True
# while run:
#     clock.tick(60)
#     for event in pygame.event.get():
#         if event.type == pygame.QUIT:
#             run = False

#     window.fill((127, 127, 127))
#     window.blit(pygameSurface, (0, 0))
#     pygame.draw.rect(window, (255, 0, 0), (240, 240, 16, 16), 2)
#     pygame.draw.rect(window, (255, 0, 0), (0, 0, 256, 256), 2)
#     pygame.display.flip()

# pygame.quit()
# exit()