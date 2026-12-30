# import pygame
# import parser

# pygame.init()
# window = pygame.display.set_mode((1000, 1000))
# clock = pygame.time.Clock()
# pygameSurface = parser.main()
# pygameSurface.get_rect()

# run = True
# while run:
#     clock.tick(60)
#     for event in pygame.event.get():
#         if event.type == pygame.QUIT:
#             run = False

#     window.fill((127, 127, 127))
#     tile = pygame.transform.scale(pygameSurface, (800, 800))
#     window.blit(tile, (0, 0))

#     pygame.draw.rect(window, (255, 0, 0), (240, 240, 16, 16), 2)
#     pygame.display.flip()

# pygame.quit()
# exit()
