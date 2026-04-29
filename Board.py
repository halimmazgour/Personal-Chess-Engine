import os
import pygame.freetype
import sys
import pygame
from CONSTANTS import *
from Piece import Piece

pygame.init()

ROOT_PATH = os.path.dirname(__file__)
FONT_PATH = os.path.join(ROOT_PATH, "assets", "fonts", "AxelRegular.TTF")
GAME_FONT = pygame.freetype.Font(FONT_PATH, 24)

def _same_positivity(n, m):
    if m == 0 or n == 0:
        return False
    if (n < 0 and m < 0) or (n > 0 and m >0):
        return True
    return False

def _find_index_2d(nested_list, target):
    for i, sublist in enumerate(nested_list):
        if target in sublist:
            return [i, sublist.index(target)]
    return None

class Board:
    def __init__(self) -> None:
        self.data = [
            [-5, -4, -3, -9, -2, -3, -4, -5],
            [-1, -1, -1, -1, -1, -1, -1, -1],
            [ 0,  0,  0,  0,  0,  0,  0,  0],
            [ 0,  0,  0,  0,  0,  0,  0,  0],
            [ 0,  0,  0,  0,  0,  0,  0,  0],
            [ 0,  0,  0,  0,  0,  0,  0,  0],
            [ 1,  1,  1,  1,  1,  1,  1,  1],
            [ 5,  4,  3,  9,  2,  3,  4,  5]
        ]
        # self.data = [
        #     [ 0,  0,  0,  0, -2,  0,  0,  0],
        #     [ 0,  0,  0,  0,  0,  0,  0,  0],
        #     [ 0,  0,  0,  0,  0,  9,  0,  0],
        #     [ 0,  0,  0,  0,  4,  0,  0,  0],
        #     [ 0,  0,  0,  0,  0,  0,  0,  0],
        #     [ 0,  0,  0,  0,  0,  0,  0,  0],
        #     [ 1,  1,  1,  1,  1,  1,  1,  1],
        #     [ 5,  4,  3,  9,  2,  3,  4,  5]
        # ]
        self.highlighted = [-1, -1]
        self.available_moves = []
        self.white_turn = True
        self.promotion_dialogue = 0
        self.promotion_yx = [-1, -1]
        self.en_passant_taker = []
        self.en_passant_pawn = [-1,-1]
        self.in_check = False
        self.end = False
        self.white_moved = [False, False, False]
        self.black_moved = [False, False, False]
        self.board_rotations = False
        self.material = {
            "rooks": 0,
            "bishops": 0,
            "knights": 0,
            "queens": 0,
            "pawns": 0,
        }
        


    def _sliding_moves_helper(self,x, y, diag=False, orth=False, checks_check = False) -> list[list[int]]:
        available_moves = []
        if diag:
            curr_x = x + 1
            curr_y = y + 1
            while not(max(curr_x, curr_y) > 7 or min(curr_x, curr_y) < 0):
                if self.data[curr_y][curr_x] == 0:
                    available_moves.append([curr_y, curr_x])
                elif _same_positivity(self.data[curr_y][curr_x], self.data[y][x]):
                    if checks_check:
                        available_moves.append([curr_y, curr_x])
                    break
                elif not _same_positivity(self.data[curr_y][curr_x], self.data[y][x]):
                    available_moves.append([curr_y, curr_x])
                    break
                curr_x += 1
                curr_y += 1

            curr_x = x + 1
            curr_y = y - 1   
            while not(max(curr_x, curr_y) > 7 or min(curr_x, curr_y) < 0):
                if self.data[curr_y][curr_x] == 0:
                    available_moves.append([curr_y, curr_x])
                elif _same_positivity(self.data[curr_y][curr_x], self.data[y][x]):
                    if checks_check:
                        available_moves.append([curr_y, curr_x])
                    break
                elif not _same_positivity(self.data[curr_y][curr_x], self.data[y][x]):
                    available_moves.append([curr_y, curr_x])
                    break
                curr_x += 1
                curr_y -= 1

            curr_x = x - 1
            curr_y = y + 1   
            while not(max(curr_x, curr_y) > 7 or min(curr_x, curr_y) < 0):
                if self.data[curr_y][curr_x] == 0:
                    available_moves.append([curr_y, curr_x])
                elif _same_positivity(self.data[curr_y][curr_x], self.data[y][x]):
                    if checks_check:
                        available_moves.append([curr_y, curr_x])
                    break
                elif not _same_positivity(self.data[curr_y][curr_x], self.data[y][x]):
                    available_moves.append([curr_y, curr_x])
                    break
                curr_x -= 1
                curr_y += 1

            curr_x = x - 1
            curr_y = y - 1   
            while not(max(curr_x, curr_y) > 7 or min(curr_x, curr_y) < 0):
                if self.data[curr_y][curr_x] == 0:
                    available_moves.append([curr_y, curr_x])
                elif _same_positivity(self.data[curr_y][curr_x], self.data[y][x]):
                    if checks_check:
                        available_moves.append([curr_y, curr_x])
                    break
                elif not _same_positivity(self.data[curr_y][curr_x], self.data[y][x]):
                    available_moves.append([curr_y, curr_x])
                    break
                curr_x -= 1
                curr_y -= 1
        
        if orth:
            curr_y = y + 1
            while curr_y < 8:
                if self.data[curr_y][x] == 0:
                    available_moves.append([curr_y, x])
                elif not _same_positivity(self.data[curr_y][x], self.data[y][x]):
                    available_moves.append([curr_y, x])
                    break
                else:
                    if checks_check:
                        available_moves.append([curr_y, x])
                    break

                curr_y += 1

            curr_y = y - 1
            while curr_y > -1:
                if self.data[curr_y][x] == 0:
                    available_moves.append([curr_y, x])
                elif not _same_positivity(self.data[curr_y][x], self.data[y][x]):
                    available_moves.append([curr_y, x])
                    break
                else:
                    if checks_check:
                        available_moves.append([curr_y, x])
                    break

                curr_y -= 1

            curr_x = x - 1
            while curr_x > -1:
                if self.data[y][curr_x] == 0:
                    available_moves.append([y, curr_x])
                elif not _same_positivity(self.data[y][curr_x], self.data[y][x]):
                    available_moves.append([y, curr_x])
                    break
                else:
                    if checks_check:
                        available_moves.append([curr_y, x])
                    break

                curr_x -= 1

            curr_x = x + 1
            while curr_x < 8:
                if self.data[y][curr_x] == 0:
                    available_moves.append([y, curr_x])
                elif not _same_positivity(self.data[y][curr_x], self.data[y][x]):
                    available_moves.append([y, curr_x])
                    break
                else:
                    if checks_check:
                        available_moves.append([curr_y, x])
                    break

                curr_x += 1
        
        return available_moves


    def draw_board(self, screen) -> None:
        self.in_check = self.is_king_in_check(self.white_turn)
        king_pos = _find_index_2d(self.data, 2 if self.white_turn else -2)
        for i in range(8):
            for j in range(8):
                color = LIGHT_SQUARE if (i + j) % 2 == 0 else DARK_SQUARE
                if [i,j] == self.highlighted:
                    pygame.draw.rect(screen, HIGHLIGHTED_SQUARE, (j * SQUARE_SIZE, i * SQUARE_SIZE + MARGIN, SQUARE_SIZE, SQUARE_SIZE))
                    pygame.draw.rect(screen, color, (j * SQUARE_SIZE + int(HIGHLIGHT_MARGIN / 2), i * SQUARE_SIZE + int(HIGHLIGHT_MARGIN / 2) + MARGIN, SQUARE_SIZE - HIGHLIGHT_MARGIN, SQUARE_SIZE - HIGHLIGHT_MARGIN))
                elif [i,j] == king_pos and self.in_check:
                    pygame.draw.rect(screen, CHECK_SQUARE, (j * SQUARE_SIZE, i * SQUARE_SIZE + MARGIN, SQUARE_SIZE, SQUARE_SIZE))
                    pygame.draw.rect(screen, color, (j * SQUARE_SIZE + int(HIGHLIGHT_MARGIN / 2), i * SQUARE_SIZE + int(HIGHLIGHT_MARGIN / 2) + MARGIN, SQUARE_SIZE - HIGHLIGHT_MARGIN, SQUARE_SIZE - HIGHLIGHT_MARGIN))
                else:
                    pygame.draw.rect(screen, color, (j * SQUARE_SIZE, i * SQUARE_SIZE + MARGIN, SQUARE_SIZE, SQUARE_SIZE))
     

    def draw_pieces(self, screen) -> None:
        # if self.white_turn:
        #     for i in range(8):
        #         for j in range(8):
        #             piece = Piece(self.data[i][j])
        #             piece.draw_piece(screen, j * SQUARE_SIZE, i * SQUARE_SIZE + MARGIN)
        # else:
        #     for i in range(8):
        #         for j in range(8):
        #             piece = Piece(self.data[7-i][7-j])
        #             piece.draw_piece(screen, j * SQUARE_SIZE, i * SQUARE_SIZE + MARGIN)

        for i in range(8):
            for j in range(8):
                piece = Piece(self.data[i][j])
                piece.draw_piece(screen, j * SQUARE_SIZE, i * SQUARE_SIZE + MARGIN)


    def draw_moves(self, screen) -> None:
        self.get_available_moves()
        for move in self.available_moves:
            cords = ((move[1]+0.5) * SQUARE_SIZE, (move[0]+0.5) * SQUARE_SIZE + MARGIN)
            pygame.draw.circle(screen, GREY, cords, SQUARE_SIZE/4)


    def draw_promotion_dialogue(self, screen) -> None:
        if self.promotion_dialogue != 0:
            rect_value = (int(WIDTH/10), int(HEIGHT/3), int(WIDTH * 0.8), int(HEIGHT/3))
            pygame.draw.rect(screen, WHITE if self.promotion_dialogue == -1 else BLACK, rect_value)
            proms = [3, 4, 5, 9]
            for i in range(4):
                piece = Piece(self.promotion_dialogue * proms[i])
                piece.draw_piece(screen, (WIDTH/6) + (i * SQUARE_SIZE * 1.5), (HEIGHT/2) - SQUARE_SIZE + MARGIN)
        else:
            return None            


    def draw_mates(self, screen):
        if self.end:
            rect_value = (int(WIDTH/10), int(HEIGHT/3), int(WIDTH * 0.8), int(HEIGHT/3))
            pygame.draw.rect(screen, WHITE, rect_value)
            endgame_text =  '========CHECKMATE========' if self.in_check else '========STALEMATE========\n'
            GAME_FONT.render_to(screen, (WIDTH/2 - WIDTH/(4.5), (HEIGHT / 2 - (HEIGHT / 12))), endgame_text, (0, 0, 0))
            endgame_text = '=======BLACK  WINS=======' if self.white_turn else '=======WHITE  WINS========'
            GAME_FONT.render_to(screen, (WIDTH/2 - WIDTH/(4.5), (HEIGHT / 2 + (HEIGHT / 12))), endgame_text, (0, 0, 0))


    def print_material(self, screen):
        self.count_material()
        c = self.material["rooks"] + self.material["bishops"] + self.material["knights"] + self.material["queens"] + self.material["pawns"]
        if c > 0:
            GAME_FONT.render_to(screen, (0, HEIGHT-20), " + " + str(c), (255, 255, 255))
        if c < 0:
            GAME_FONT.render_to(screen, (0, 0), " + " + str(abs(c)), (255, 255, 255))


    def highlight_square(self, x, y) -> None:
        if y < MARGIN or y > 8 * SQUARE_SIZE + MARGIN:
            x_index = -1
            y_index = -1
        else:
            x_index = int(x // SQUARE_SIZE)
            y_index = int((y - MARGIN) // SQUARE_SIZE)
        
        if self.data[y_index][x_index] != 0:
            if self.white_turn and self.data[y_index][x_index] > 0:
                self.highlighted[0], self.highlighted[1] = y_index, x_index
            elif not self.white_turn and self.data[y_index][x_index] < 0:
                self.highlighted[0], self.highlighted[1] = y_index, x_index
        else:
            self.highlighted[0], self.highlighted[1] = -1, -1


    def move_piece(self, x_index, y_index) -> None:
        past_en_passant_taker = self.en_passant_taker
        past_en_passant_pawn = self.en_passant_pawn
        self.en_passant_taker = []
        self.en_passant_pawn = [-1,-1]

        if self.board_rotations:
            should_swap = True

            if [self.highlighted[0], self.highlighted[1]] in past_en_passant_taker and past_en_passant_pawn[0] == y_index and past_en_passant_pawn[1] == x_index:
                self.data[y_index][x_index] = self.data[self.highlighted[0]][self.highlighted[1]]
                self.data[y_index + 1][x_index] = 0
            elif abs(self.data[self.highlighted[0]][self.highlighted[1]]) == 1 and y_index == 0:
                self.trigger_promotion(self.data[self.highlighted[0]][self.highlighted[1]])
                self.promotion_yx = [y_index, x_index]
                should_swap = False
            elif abs(self.data[self.highlighted[0]][self.highlighted[1]]) == 2 and abs(x_index - self.highlighted[1]) == 2:
                if x_index == 6:
                    self.data[y_index][6] = self.data[y_index][4]
                    self.data[y_index][5] = self.data[y_index][7]
                    self.data[y_index][7] = 0
                    self.data[y_index][4] = 0
                elif x_index == 2:
                    self.data[y_index][2] = self.data[y_index][4]
                    self.data[y_index][3] = self.data[y_index][0]
                    self.data[y_index][0] = 0
                    self.data[y_index][4] = 0
                elif x_index == 1:
                    self.data[y_index][1] = self.data[y_index][3]
                    self.data[y_index][2] = self.data[y_index][0]
                    self.data[y_index][0] = 0
                    self.data[y_index][3] = 0
                elif x_index == 5:
                    self.data[y_index][5] = self.data[y_index][3]
                    self.data[y_index][4] = self.data[y_index][7]
                    self.data[y_index][7] = 0
                    self.data[y_index][3] = 0
            else:
                self.data[y_index][x_index] = self.data[self.highlighted[0]][self.highlighted[1]]
                
                # castle breaking
                if self.data[y_index][x_index] == 2:
                    self.white_moved[1] = True
                if self.data[y_index][x_index] == -2:
                    self.black_moved[1] = True
                if y_index == 0:
                    if x_index == 0:
                        self.white_moved[0] = True
                    if x_index == 7:
                        self.white_moved[2] = True
                if y_index == 7:
                    if x_index == 0:
                        self.black_moved[0] = True
                    if x_index == 7:
                        self.black_moved[2] = True
                    

                # en-passant prep
                if abs(self.data[y_index][x_index]) == 1 and abs(y_index - self.highlighted[0]) == 2:
                    self.en_passant_pawn = [2, 7 - x_index]
                    if x_index > 0:
                        if self.data[y_index][x_index - 1] == self.data[y_index][x_index] * (-1):
                            self.en_passant_taker.append([7 - y_index, 7 - x_index + 1])
                    if x_index < 7:
                        if self.data[y_index][x_index + 1] == self.data[y_index][x_index] * (-1):
                            self.en_passant_taker.append([7 - y_index, 7 - x_index - 1])

            self.data[self.highlighted[0]][self.highlighted[1]] = 0
            self.highlighted = [-1, -1]
            self.white_turn = not self.white_turn

            if should_swap:
                self.swap_board()
        else:
            if [self.highlighted[0], self.highlighted[1]] in past_en_passant_taker and past_en_passant_pawn[0] == y_index and past_en_passant_pawn[1] == x_index:
                self.data[y_index][x_index] = self.data[self.highlighted[0]][self.highlighted[1]]
                self.data[y_index + 1 if self.white_turn else y_index - 1][x_index] = 0
            elif self.data[self.highlighted[0]][self.highlighted[1]] == -1 and y_index == 7:
                self.trigger_promotion(-1)
                self.promotion_yx = [y_index, x_index]
            elif self.data[self.highlighted[0]][self.highlighted[1]] == 1 and y_index == 0:
                self.trigger_promotion(1)
                self.promotion_yx = [y_index, x_index]
            elif abs(self.data[self.highlighted[0]][self.highlighted[1]]) == 2 and abs(x_index - self.highlighted[1]) == 2:
                if x_index == 6:
                    self.data[y_index][6] = self.data[y_index][4]
                    self.data[y_index][5] = self.data[y_index][7]
                    self.data[y_index][7] = 0
                    self.data[y_index][4] = 0
                elif x_index == 2:
                    self.data[y_index][2] = self.data[y_index][4]
                    self.data[y_index][3] = self.data[y_index][0]
                    self.data[y_index][0] = 0
                    self.data[y_index][4] = 0
            else:
                self.data[y_index][x_index] = self.data[self.highlighted[0]][self.highlighted[1]]
                
                # castle breaking
                if self.data[y_index][x_index] == 2:
                    self.white_moved[1] = True
                if self.data[y_index][x_index] == -2:
                    self.black_moved[1] = True
                if y_index == 0:
                    if x_index == 0:
                        self.white_moved[0] = True
                    if x_index == 7:
                        self.white_moved[2] = True
                if y_index == 7:
                    if x_index == 0:
                        self.black_moved[0] = True
                    if x_index == 7:
                        self.black_moved[2] = True
                    

                # en-passant prep
                if abs(self.data[y_index][x_index]) == 1 and abs(y_index - self.highlighted[0]) == 2:
                    self.en_passant_pawn = [y_index + 1 if self.white_turn else y_index - 1, x_index]
                    if x_index > 0:
                        if self.data[y_index][x_index - 1] == self.data[y_index][x_index] * (-1):
                            self.en_passant_taker.append([y_index, x_index - 1])
                    if x_index < 7:
                        if self.data[y_index][x_index + 1] == self.data[y_index][x_index] * (-1):
                            self.en_passant_taker.append([y_index, x_index + 1])

            self.data[self.highlighted[0]][self.highlighted[1]] = 0
            self.highlighted = [-1, -1]
            self.white_turn = not self.white_turn


    def trigger_promotion(self, color) -> None:
        self.promotion_dialogue = color


    def promote(self, x) -> None:
        x_index = int((x - (WIDTH/6)) // (SQUARE_SIZE * 1.5))
        proms = [3, 4, 5, 9]
        piece_d = proms[x_index] * self.promotion_dialogue
        
        self.data[self.promotion_yx[0]][self.promotion_yx[1]] = piece_d
        self.promotion_dialogue = 0
        self.promotion_yx = [-1, -1]
        if self.board_rotations:
            self.swap_board()


    def get_available_moves_helper(self, y, x, checks_check = False) -> list[list[int]]:
        # initing
        available_moves = []
        if y == -1 or x == -1:
            return available_moves
        
        # black pawn if not board rotations
        if self.data[y][x] == -1 and not self.board_rotations:
            if [y, x] in self.en_passant_taker:
                available_moves.append(self.en_passant_pawn)
            
            if checks_check:
                if x > 0 and y < 7:
                    available_moves.append([y+1,x-1])
                if x < 7 and y < 7:
                    available_moves.append([y+1,x+1])
            else:
                if x > 0 and y < 7:
                    if self.data[y+1][x-1] == 0:
                        pass
                    elif not _same_positivity(self.data[y][x], self.data[y+1][x-1]):
                        available_moves.append([y+1,x-1])
                if x < 7 and y < 7:
                    if self.data[y+1][x+1] == 0:
                        pass
                    elif not _same_positivity(self.data[y][x], self.data[y+1][x+1]):
                        available_moves.append([y+1,x+1])
                
                if y < 7:
                    if self.data[y+1][x] == 0:
                        available_moves.append([y+1,x])
                    else:
                        return available_moves
                if y < 6:
                    if self.data[y+2][x] == 0 and y == 1:
                        available_moves.append([y+2, x])

        # white pawn (using abs val becuz if not board rotations both black and white pawns go in this if statement)
        if abs(self.data[y][x]) == 1:
            if [y, x] in self.en_passant_taker:
                available_moves.append(self.en_passant_pawn)

            if checks_check:
                if y > 0 and x > 0:
                    available_moves.append([y-1,x-1])
                if y > 0 and x < 7:
                    available_moves.append([y-1,x+1])
            else:
                if y > 0 and x > 0:
                    if self.data[y-1][x-1] == 0:
                        pass
                    elif not _same_positivity(self.data[y][x], self.data[y-1][x-1]):
                        available_moves.append([y-1,x-1])
                if y > 0 and x < 7:
                    if self.data[y-1][x+1] == 0:
                        pass
                    elif not _same_positivity(self.data[y][x], self.data[y-1][x+1]):
                        available_moves.append([y-1,x+1])

                if y > 0:
                    if self.data[y-1][x] == 0:
                        available_moves.append([y-1,x])
                    else:
                        return available_moves
                if y > 1: 
                    if self.data[y-2][x] == 0 and y == 6:
                        available_moves.append([y-2, x])
        
        # knights
        if abs(self.data[y][x]) == 4:
            possible_moves = [[y-2, x+1], [y-2, x-1], [y+2, x+1], [y+2, x-1], [y-1, x+2], [y+1, x+2], [y+1, x-2], [y-1, x-2]]
            for poss_move in possible_moves:
                if max(poss_move) > 7 or min(poss_move) < 0:
                    pass
                elif _same_positivity(self.data[y][x], self.data[poss_move[0]][poss_move[1]]):
                    if checks_check:
                        available_moves.append(poss_move)
                else:
                    available_moves.append(poss_move)

        # bishop
        if abs(self.data[y][x]) == 3:
            available_moves += self._sliding_moves_helper(x, y, diag=True, checks_check=checks_check)
            
        # rook
        if abs(self.data[y][x]) == 5:
            available_moves += self._sliding_moves_helper(x, y, diag=False, orth=True, checks_check=checks_check)

        # queen
        if abs(self.data[y][x]) == 9:
            available_moves += self._sliding_moves_helper(x, y, diag=True, orth=True, checks_check=checks_check)

        # king
        if abs(self.data[y][x]) == 2:
            if checks_check:
                possible_moves = [[y-1, x], [y-1, x+1], [y, x+1], [y+1, x+1], [y+1, x], [y+1, x-1], [y, x-1], [y-1, x-1]]
                for poss_move in possible_moves:
                    if max(poss_move) > 7 or min(poss_move) < 0:
                        pass
                    elif _same_positivity(self.data[y][x], self.data[poss_move[0]][poss_move[1]]):
                        available_moves.append(poss_move)
                    else:
                        available_moves.append(poss_move)
            else:
                possible_moves = [[y-1, x], [y-1, x+1], [y, x+1], [y+1, x+1], [y+1, x], [y+1, x-1], [y, x-1], [y-1, x-1]]
                danger_moves = []
                for i in range(8):
                    for j in range(8):
                        if self.data[i][j] == 0:
                            pass
                        elif _same_positivity(self.data[i][j], self.data[y][x]):
                            pass
                        elif not _same_positivity(self.data[i][j], self.data[y][x]):
                            danger_moves.extend(self.get_available_moves_helper(i, j, True))

                # castling
                if self.white_turn and not self.white_moved[1]:
                    if self.data[7][5] == 0 and self.data[7][6] == 0 and self.data[7][7] == 5 and not self.white_moved[2] and not [7, 5] in danger_moves:
                        possible_moves.append([7, 6])
                    if self.data[7][3] == 0 and self.data[7][2] == 0 and self.data[7][1] == 0 and self.data[7][0] == 5 and not self.white_moved[0] and not [7, 3] in danger_moves:
                        possible_moves.append([7, 2])

                if (not self.white_turn) and (not self.black_moved[1]):
                    if self.board_rotations:
                        if self.data[7][1] == 0 and self.data[7][2] == 0 and self.data[7][0] == -5 and not self.black_moved[2] and not [7, 2] in danger_moves:
                            possible_moves.append([7, 1])
                        if self.data[7][4] == 0 and self.data[7][5] == 0 and self.data[7][6] == 0 and self.data[7][7] == -5 and not self.black_moved[0] and not [7, 4] in danger_moves:
                            possible_moves.append([7, 5])
                    else:
                        if self.data[0][5] == 0 and self.data[0][6] == 0 and self.data[0][7] == -5 and not self.black_moved[2] and not [0, 5] in danger_moves:
                            possible_moves.append([0, 6])
                        if self.data[0][3] == 0 and self.data[0][2] == 0 and self.data[0][1] == 0 and self.data[0][0] == -5 and not self.black_moved[0] and not [0, 3] in danger_moves:
                            possible_moves.append([0, 2])

                for poss_move in possible_moves:
                    if max(poss_move) > 7 or min(poss_move) < 0:
                        pass
                    elif _same_positivity(self.data[y][x], self.data[poss_move[0]][poss_move[1]]):
                        pass
                    elif poss_move in danger_moves:
                        pass
                    else:
                        available_moves.append(poss_move)                                    

        if checks_check:
            return available_moves
        else:
            safe_available_moves = []
            for move in available_moves:
                if self.is_legal_move([y,x], move):
                    safe_available_moves.append(move)
            
            return safe_available_moves


    def get_available_moves(self) -> None:
        self.available_moves = self.get_available_moves_helper(self.highlighted[0], self.highlighted[1])


    def is_legal_move(self, start_yx, end_yx) -> bool:
        past_data = [row[:] for row in self.data]
        past_turn = self.white_turn
        
        moving_piece = self.data[start_yx[0]][start_yx[1]]
        target_square = self.data[end_yx[0]][end_yx[1]]
        
        # --- EN PASSANT CHECK ---
        if abs(moving_piece) == 1 and start_yx[1] != end_yx[1] and target_square == 0:
            self.data[start_yx[0]][end_yx[1]] = 0

        self.data[end_yx[0]][end_yx[1]] = moving_piece
        self.data[start_yx[0]][start_yx[1]] = 0

        king_safe = not self.is_king_in_check(past_turn) 
        
        self.data = past_data
        self.white_turn = past_turn
        
        return king_safe
    

    def is_king_in_check(self, white_turn) -> bool:
        king_pos = _find_index_2d(self.data, 2 if white_turn else -2)
        for i in range(8):
            for j in range(8):
                if self.data[i][j] == 0:
                    pass
                elif _same_positivity(self.data[i][j], self.data[king_pos[0]][king_pos[1]]):
                    pass
                elif not _same_positivity(self.data[i][j], self.data[king_pos[0]][king_pos[1]]):
                    if king_pos in self.get_available_moves_helper(i, j, True):
                        return True


    def check_mates(self) -> None:
        if self.end:
            pass
        else:
            has_moves = any(
                self.get_available_moves_helper(i, j)
                for i in range(8) for j in range(8)
                if self.data[i][j] != 0 
                and _same_positivity(self.data[i][j], 1 if self.white_turn else -1)
            )
            if not has_moves:
                self.end = True
                if self.in_check:
                    print("========CHECKMATE========")
                    print("BLACK WINS" if self.white_turn else "WHITE WINS")
                else:
                    print("========STALEMATE========")
                    print("DRAW")
            
        # print("============================================")
        # for i in range(8):
        #     for j in range(8):
        #         if self.data != 0 and _same_positivity(self.data[i][j], 1 if self.white_turn else -1):
        #             print("----------------")
        #             print(i, j)
        #             print("here:", self.get_available_moves_helper(i, j))


    def count_material(self):
        self.material = {
            "rooks": 0,
            "bishops": 0,
            "knights": 0,
            "queens": 0,
            "pawns": 0,
        }
        for i in range(8):
            for j in range(8):
                if abs(self.data[i][j]) == 5:
                    self.material["rooks"] += self.data[i][j]
                if abs(self.data[i][j]) == 3:
                    self.material["bishops"] += self.data[i][j]
                if abs(self.data[i][j]) == 4:
                    self.material["knights"] += 3 if self.data[i][j] > 0 else -3
                if abs(self.data[i][j]) == 9:
                    self.material["queens"] += self.data[i][j]
                if abs(self.data[i][j]) == 1:
                    self.material["pawns"] += self.data[i][j]


    def swap_board(self):
        new_data = [row[-1::-1] for row in self.data[-1::-1]]
        self.data = [row[:] for row in new_data]