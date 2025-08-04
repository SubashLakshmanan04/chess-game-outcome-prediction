import pygame
import chess
import random

pygame.init()

SQUARE_SIZE = 60
BOARD_SIZE = SQUARE_SIZE * 8
WIDTH, HEIGHT = BOARD_SIZE, BOARD_SIZE + 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_SQUARE = (222, 184, 135)
DARK_SQUARE = (139, 69, 19)
HIGHLIGHT_COLOR = (50, 205, 50)
MOVE_HIGHLIGHT_COLOR = (173, 216, 230)
LAST_MOVE_COLOR = (255, 0, 0)

board = chess.Board()
move_counter = 0
last_move = None

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess AI")

pieces = {}
for piece in ['K', 'Q', 'R', 'B', 'N', 'P']:
    pieces[piece] = pygame.transform.scale(
        pygame.image.load(f"C:\\Users\\Nandakumaran\\OneDrive\\Documents\\chess_game\\assets\\images\\imgs-80px\\{piece}1.png"),
        (SQUARE_SIZE, SQUARE_SIZE)
    )
    pieces[piece.lower()] = pygame.transform.scale(
        pygame.image.load(f"C:\\Users\\Nandakumaran\\OneDrive\\Documents\\chess_game\\assets\\images\\imgs-80px\\{piece}.png"),
        (SQUARE_SIZE, SQUARE_SIZE)
    )

move_sound = pygame.mixer.Sound("C:\\Users\\Nandakumaran\\OneDrive\\Documents\\chess_game\\assets\\sounds\\move.wav")
capture_sound = pygame.mixer.Sound("C:\\Users\\Nandakumaran\\OneDrive\\Documents\\chess_game\\assets\\sounds\\move.wav")

def draw_board(selected_square=None):
    possible_moves = []
    if selected_square is not None:
        possible_moves = [move.to_square for move in board.legal_moves if move.from_square == selected_square]
    
    for row in range(8):
        for col in range(8):
            color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
            square_rect = pygame.Rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)

            square = chess.square(col, 7 - row)
            if square == selected_square:
                pygame.draw.rect(screen, HIGHLIGHT_COLOR, square_rect)
            elif square in possible_moves:
                pygame.draw.rect(screen, MOVE_HIGHLIGHT_COLOR, square_rect)
            elif last_move and (square == last_move.from_square or square == last_move.to_square):
                pygame.draw.rect(screen, LAST_MOVE_COLOR, square_rect)
            else:
                pygame.draw.rect(screen, color, square_rect)

            piece = board.piece_at(square)
            if piece:
                piece_name = piece.symbol()
                screen.blit(pieces[piece_name], square_rect)

def display_result(message):
    font = pygame.font.SysFont(None, 36)
    text = font.render(message, True, BLACK)
    screen.blit(text, (20, BOARD_SIZE + 10))

def get_square_from_mouse(mouse_x, mouse_y):
    col = mouse_x // SQUARE_SIZE
    row = mouse_y // SQUARE_SIZE
    return chess.square(col, 7 - row)

def handle_player_move(start_square, end_square):
    global move_counter, last_move
    move = chess.Move(start_square, end_square)
    if move in board.legal_moves:
        board.push(move)
        last_move = move
        if board.is_capture(move):
            move_counter = 0
            capture_sound.play()
        else:
            move_counter += 1
            move_sound.play()
        return True
    else:
        display_result("Illegal Move!")
        return False

def minimax(board, depth, alpha, beta, is_maximizing):
    if depth == 0 or board.is_game_over():
        return evaluate_board(board)

    legal_moves = list(board.legal_moves)
    if is_maximizing:
        max_eval = float('-inf')
        for move in legal_moves:
            board.push(move)
            eval = minimax(board, depth - 1, alpha, beta, False)
            board.pop()
            if eval > max_eval:
                max_eval = eval
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = float('inf')
        for move in legal_moves:
            board.push(move)
            eval = minimax(board, depth - 1, alpha, beta, True)
            board.pop()
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break
        return min_eval

def handle_ai_move():
    ai_move = get_ai_move()
    if ai_move:
        board.push(ai_move)
        global last_move
        last_move = ai_move
        return True
    return False

def evaluate_board(board):
    if board.is_checkmate():
        if board.turn == chess.WHITE:
            return -10000
        else:
            return 10000

    if board.is_check():
        return 500

    material = 0
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            value = piece_value(piece)
            if piece.color == board.turn:
                material += value
            else:
                material -= value

            if board.is_capture(chess.Move(square, square)):
                material += value * 2
    return material

def get_ai_move():
    best_move = None
    max_eval = float('-inf')

    for move in board.legal_moves:
        board.push(move)
        if board.is_checkmate():
            best_move = move
            board.pop()
            break
        board.pop()

    if not best_move:
        for move in board.legal_moves:
            board.push(move)
            eval = minimax(board, 3, float('-inf'), float('inf'), False)
            board.pop()
            if eval > max_eval:
                max_eval = eval
                best_move = move

    print(f"Best AI move: {best_move} with evaluation: {max_eval}")
    return best_move

def piece_value(piece):
    values = {
        chess.PAWN: 1,
        chess.KNIGHT: 30,
        chess.BISHOP: 30,
        chess.ROOK: 50,
        chess.QUEEN: 90,
        chess.KING: 0
    }
    return values.get(piece.piece_type, 0)

def display_check_message():
    font = pygame.font.SysFont(None, 36)
    text = font.render("Check!", True, (255, 0, 0))
    screen.blit(text, (WIDTH // 2 - text.get_width() // 2, BOARD_SIZE + 10))

def main():
    global move_counter, last_move
    selected_square = None
    player_turn = True

    running = True
    while running:
        screen.fill(WHITE)
        draw_board(selected_square)

        font = pygame.font.SysFont(None, 24)
        move_text = font.render(f" ", True, (0, 0, 0))
        screen.blit(move_text, (20, BOARD_SIZE + 40))

        if board.is_check():
            display_check_message()

        if board.is_game_over():
            result = "Game Over: "
            if board.is_checkmate():
                result += "Checkmate!"
            elif board.is_stalemate():
                result += "Stalemate!"
            elif board.is_insufficient_material():
                result += "Insufficient Material!"
            elif board.is_fifty_moves():
                result += "50 Move Draw!"
            display_result(result)
            pygame.display.flip()
            pygame.time.wait(2000)
            break

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                square = get_square_from_mouse(mouse_x, mouse_y)

                if selected_square is None:
                    if board.piece_at(square) is not None:
                        selected_square = square
                else:
                    if handle_player_move(selected_square, square):
                        selected_square = None
                        player_turn = False
                    else:
                        selected_square = None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not player_turn:
                        ai_move = get_ai_move()
                        board.push(ai_move)
                        last_move = ai_move
                        player_turn = True

        pygame.time.Clock().tick(30)

if __name__ == "__main__":
    main()
