from django.shortcuts import render, redirect

# Create your views here.

from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache

from .forms import JoinForm, LoginForm
from .models import Chessboard, GameState

#@never_cache
@login_required(login_url="/login/")
def home(request):

    pieces = [
        ["r", "n", "b", "q", "k", "b", "n", "r"],
        ["p", "p", "p", "p", "p", "p", "p", "p"],
        ["", "", "", "", "", "", "", ""],
        ["", "", "", "", "", "", "", ""],
        ["", "", "", "", "", "", "", ""],
        ["", "", "", "", "", "", "", ""],
        ["P", "P", "P", "P", "P", "P", "P", "P"],
        ["R", "N", "B", "Q", "K", "B", "N", "R"],
    ]

    # Create any missing squares without overwriting saved pieces
    for row_index in range(8):
        for col_index in range(8):
            location = chr(ord("a") + col_index) + str(8 - row_index)

            Chessboard.objects.get_or_create(user=request.user, location=location, defaults={"piece": pieces[row_index][col_index]})

    move_message = ""

    game_state, created = GameState.objects.get_or_create(user=request.user)

    if game_state.last_source and game_state.last_destination:
        last_move = {
            "source": game_state.last_source,
            "destination": game_state.last_destination,
            "piece": game_state.last_piece,
        }
    else:
        last_move = None

    # Process a move or reset request
    if request.method == "POST":

        if request.POST.get("reset") == "1":
            # Restore every square to its starting piece
            for row_index in range(8):
                for col_index in range(8):
                    location = chr(ord("a") + col_index) + str(8 - row_index)

                    square = Chessboard.objects.get(user=request.user, location=location)

                    square.piece = pieces[row_index][col_index]
                    square.save()

            move_message = "Chessboard reset successfully."
            game_state.last_source = ""
            game_state.last_destination = ""
            game_state.last_piece = ""
            game_state.save()
            return redirect("/")

        else:
            source = request.POST.get("source", "").strip().lower()
            destination = request.POST.get("destination", "").strip().lower()

            valid_squares = []

            for row_index in range(8):
                for col_index in range(8):
                    location = chr(ord("a") + col_index) + str(8 - row_index)
                    valid_squares.append(location)

            if source not in valid_squares or destination not in valid_squares:
                move_message = "Invalid square. Enter a square such as e2 or e4."

            elif source == destination:
                move_message = "Source and destination must be different."

            else:
                source_square = Chessboard.objects.get(user=request.user, location=source)

                destination_square = Chessboard.objects.get(user=request.user, location=destination)

                if source_square.piece == "":
                    move_message = "There is no piece on the source square."

                
                else:
                    # Load this user's pieces into a dictionary
                    saved_squares = Chessboard.objects.filter(user=request.user)

                    current_board = {}

                    for square in saved_squares:
                        current_board[square.location] = square.piece

                    # Check whether the requested move is legal
                    if not is_legal_move(current_board, source, destination, last_move):
                        move_message = "Illegal move. Check the piece's movement rules."

                    else:
                        source_piece = current_board[source]

                        # Make a copy of the board to test the move
                        test_board = current_board.copy()

                        test_board[destination] = source_piece
                        test_board[source] = ""

                        # En passant removes the pawn beside the moving pawn
                        if (source_piece.lower() == "p" and current_board[destination] == "" and source[0] != destination[0]):
                            captured_square = destination[0] + source[1]
                            test_board[captured_square] = ""

                        # A move is not allowed if it leaves your own king in check
                        if is_in_check(test_board, source_piece.isupper()):
                            move_message = "Illegal move. Your king would be in check."

                        else:
                            source_square = Chessboard.objects.get(user=request.user, location=source)
                            destination_square = Chessboard.objects.get(user=request.user, location=destination)

                        # En passant removes the captured pawn
                            if (source_piece.lower() == "p" and current_board[destination] == "" and source[0] != destination[0]):
                                captured_square = destination[0] + source[1]

                                captured_square_object = Chessboard.objects.get(user=request.user, location=captured_square)

                                captured_square_object.piece = ""
                                captured_square_object.save()

                            destination_square.piece = source_square.piece
                            source_square.piece = ""

                            source_square.save()
                            destination_square.save()

                            # Remember this move for en passant
                            game_state.last_source = source
                            game_state.last_destination = destination
                            game_state.last_piece = source_piece
                            game_state.save()

                            # Check whether the other king is now in check
                            opponent_is_white = not source_piece.isupper()

                            if is_in_check(test_board, opponent_is_white):

                                # Check whether the opponent has any legal moves
                                if not has_legal_moves(test_board, opponent_is_white, last_move):
                                    move_message = "Checkmate!"
                                else:
                                    move_message = "Check!"
                            else:
                                move_message = "Piece moved successfully."

                            return redirect("/")


    # Convert stored piece letters into chess symbols
    symbols = {
        "r": "&#9820;",
        "n": "&#9822;",
        "b": "&#9821;",
        "q": "&#9819;",
        "k": "&#9818;",
        "p": "&#9823;",
        "R": "&#9814;",
        "N": "&#9816;",
        "B": "&#9815;",
        "Q": "&#9813;",
        "K": "&#9812;",
        "P": "&#9817;",
        "": "&nbsp;",
    }

    board = []

    for row_index in range(8):
        row = []

        for col_index in range(8):
            location = chr(ord("a") + col_index) + str(8 - row_index)

            square = Chessboard.objects.get(user=request.user, location=location)

            row.append({"location": location, "piece": symbols[square.piece],})

        board.append(row)

    return render(request, "app1/chess.html", {"board": board, "move_message": move_message,})


def history(request):
    return render(request, "app1/history.html")


def rules(request):
    return render(request, "app1/rules.html")


def about(request):
    return render(request, "app1/about.html")


def join(request):
    if (request.method == "POST"):
        join_form = JoinForm(request.POST)
        if (join_form.is_valid()):
            # Save form data to DB
            user = join_form.save()
            # Encrypt the password
            user.set_password(user.password)
            # Save encrypted password to DB
            user.save()
            # Success! Redirect to home page.
            return redirect("/")
        else:
            # Form invalid, print errors to console
            page_data = { "join_form": join_form }
            return render(request, 'app1/join.html', page_data)
    else:
        page_data = { "join_form": JoinForm }
        return render(request, 'app1/join.html', page_data)


@never_cache
def user_login(request):
    if (request.method == 'POST'):
        login_form = LoginForm(request.POST)
        if login_form.is_valid():
            # First get the username and password supplied
            username = login_form.cleaned_data["username"]
            password = login_form.cleaned_data["password"]
            # Django's built-in authentication function:
            user = authenticate(username=username, password=password)
            # If we have a user
            if user:
                #Check it the account is active
                if user.is_active:
                    # Log the user in.
                    login(request,user)
                    # Send the user back to homepage
                    return redirect("/")
                else:
                    # If account is not active:
                    return HttpResponse("Your account is not active.")
            else:
                print("Someone tried to login and failed.")
                print("They used username: {} and password: {}".format(username,password))
                return render(request, 'app1/login.html', {"login_form": LoginForm})
    else:
        #Nothing has been provided for username or password.
        return render(request, 'app1/login.html', {"login_form": LoginForm})

@login_required(login_url='/login/')    
def user_logout(request):
    # Log out the user.
    logout(request)
    # Return to homepage.
    return redirect("/")



def is_legal_move(board, source, destination, last_move=None):
    # Get the piece at each square
    piece = board[source]
    target = board[destination]

    # The source square must contain a piece
    if piece == "":
        return False

    # Convert the square names into file and rank numbers
    source_file = ord(source[0]) - ord("a")
    source_rank = int(source[1])

    destination_file = ord(destination[0]) - ord("a")
    destination_rank = int(destination[1])

    # Calculate the movement distance
    file_change = destination_file - source_file
    rank_change = destination_rank - source_rank

    # Determine whether the piece is white or black
    is_white = piece.isupper()

    # A piece cannot capture another piece of its own color
    if target != "":
        if piece.isupper() == target.isupper():
            return False

    # Determine which direction a pawn moves
    if is_white:
        pawn_direction = 1
        starting_rank = 2
    else:
        pawn_direction = -1
        starting_rank = 7

    # Pawn movement
    if piece.lower() == "p":

        # Move forward one square
        if file_change == 0 and rank_change == pawn_direction:
            return target == ""

        # Move forward two squares from the starting rank
        if (file_change == 0 and source_rank == starting_rank and rank_change == 2 * pawn_direction):
            middle_rank = source_rank + pawn_direction
            middle_square = source[0] + str(middle_rank)

            return target == "" and board[middle_square] == ""

        # Normal pawn capture
        if abs(file_change) == 1 and rank_change == pawn_direction:
            if target != "":
                return True

            # En passant
            if last_move is not None:
                last_source = last_move["source"]
                last_destination = last_move["destination"]
                last_piece = last_move["piece"]

                # The last move must have been a pawn
                if last_piece.lower() == "p":

                    # The pawn must have moved exactly two squares
                    if abs(int(last_destination[1]) - int(last_source[1])) == 2:

                        # The pawn must be beside the current pawn
                        if (last_destination[1] == source[1] and abs( ord(last_destination[0]) - ord(source[0])) == 1):

                            # The destination must be behind that pawn
                            if (destination[0] == last_destination[0] and int(destination[1]) == int(last_destination[1]) + pawn_direction and board[last_destination] == last_piece):
                                return True

            return False

        return False

    # Knight movement
    if piece.lower() == "n":
        return ((abs(file_change) == 2 and abs(rank_change) == 1) or (abs(file_change) == 1 and abs(rank_change) == 2))

    # King movement
    if piece.lower() == "k":
        return (abs(file_change) <= 1 and abs(rank_change) <= 1 and (file_change != 0 or rank_change != 0))

    # Rook movement
    if piece.lower() == "r":
        if file_change != 0 and rank_change != 0:
            return False

    # Bishop movement
    elif piece.lower() == "b":
        if abs(file_change) != abs(rank_change):
            return False

    # Queen movement
    elif piece.lower() == "q":
        if (file_change != 0 and rank_change != 0 and abs(file_change) != abs(rank_change)):
            return False

    # Check that sliding pieces have a clear path
    step_file = 0

    if file_change > 0:
        step_file = 1
    elif file_change < 0:
        step_file = -1

    step_rank = 0

    if rank_change > 0:
        step_rank = 1
    elif rank_change < 0:
        step_rank = -1

    current_file = source_file + step_file
    current_rank = source_rank + step_rank

    while (current_file != destination_file or current_rank != destination_rank):
        current_square = chr(ord("a") + current_file) + str(current_rank)

        if board[current_square] != "":
            return False

        current_file += step_file
        current_rank += step_rank

    return True

def find_king(board, white):
    # Find the king belonging to the requested color
    for location in board:
        piece = board[location]

        if white and piece == "K":
            return location

        if not white and piece == "k":
            return location

    return None

def is_in_check(board, white):
    # Find the king
    king_square = find_king(board, white)

    if king_square is None:
        return False

    # Check whether any enemy piece can attack the king
    for source in board:
        piece = board[source]

        if piece == "":
            continue

        # Only look at the opposite color
        if piece.isupper() == white:
            continue

        if is_legal_move(board, source, king_square):
            return True

    return False

def has_legal_moves(board, white, last_move=None):
    # Try every piece belonging to this color
    for source in board:
        piece = board[source]

        if piece == "":
            continue

        if piece.isupper() != white:
            continue

        # Try moving that piece to every square
        for destination in board:

            if source == destination:
                continue

            if not is_legal_move(board, source, destination, last_move):
                continue

            # Make a copy of the board
            test_board = board.copy()

            test_board[destination] = test_board[source]
            test_board[source] = ""

            # If the move is en passant, remove the captured pawn
            if (
                piece.lower() == "p"
                and board[destination] == ""
                and source[0] != destination[0]
            ):
                captured_square = (
                    destination[0] + source[1]
                )

                test_board[captured_square] = ""

            # The move is legal if it does not leave
            # this player's king in check
            if not is_in_check(test_board, white):
                return True

    return False