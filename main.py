import pygame
import pygame.freetype
import os
import sys
from CONSTANTS import *
from Board import Board

ROOT_PATH = os.path.dirname(__file__)

pygame.init()

FONT_PATH = os.path.join(ROOT_PATH, "assets", "fonts", "AxelRegular.TTF")
GAME_FONT = pygame.freetype.Font(FONT_PATH, 24)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess")
clock = pygame.time.Clock()


board = Board()


running = True
while running:
    # reset screen
    screen.fill(BLACK)

    # event Handling 
    for event in pygame.event.get():
        if event.type == pygame.QUIT: 
            running = False
        if board.end:
            pass
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: 
                if not board.promotion_dialogue:
                    if board.highlighted[0] == board.highlighted[1] == -1:
                        board.highlight_square(event.pos[0], event.pos[1])
                    else:
                        x_index = int(event.pos[0] // SQUARE_SIZE)
                        y_index = int((event.pos[1] - MARGIN) // SQUARE_SIZE)
                        if [y_index, x_index] in board.available_moves:
                            if event.pos[1] < MARGIN or event.pos[1] > 8 * SQUARE_SIZE + MARGIN:
                                pass
                            else:
                                board.move_piece(x_index, y_index)
                        else:
                            board.highlight_square(event.pos[0], event.pos[1])
                else:
                    if (HEIGHT/2) - SQUARE_SIZE + MARGIN < event.pos[1] < (HEIGHT/2) + MARGIN:
                        if (WIDTH/6) < event.pos[0] < (WIDTH/6) + (6 * SQUARE_SIZE):
                            board.promote(event.pos[0])
                    else:
                        pass

    # drawing

    board.draw_board(screen)
    board.draw_pieces(screen)
    board.draw_moves(screen)
    board.draw_promotion_dialogue(screen)
    board.check_mates()
    board.draw_mates(screen)
    board.print_material(screen)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()