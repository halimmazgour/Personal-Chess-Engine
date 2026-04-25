import pygame
from CONSTANTS import *

class Piece():
    def __init__(self, data) -> None:
        self.data = data

    def draw_piece(self, screen, x, y):
        image_link = 'black-' if self.data < 0 else 'white-'
        if abs(self.data) == 1:
            image_link += 'pawn'

        if abs(self.data) == 2:
            image_link += 'king'

        if abs(self.data) == 3:
            image_link += 'bishop'

        if abs(self.data) == 4:
            image_link += 'knight'

        if abs(self.data) == 5:
            image_link += 'rook'

        if abs(self.data) == 9:
            image_link += 'queen'
        
        if self.data == 0:
            return None

        image = pygame.image.load(f"C:\\Users\\DELL\\Desktop\\halim\\.projects\\chess\\pieces\\{image_link}.png").convert_alpha()
        sized_image = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))  
        screen.blit(sized_image, (x, y)) 
        

        