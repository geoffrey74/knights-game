import argparse
import os
import random
import time
import matplotlib.pyplot as plt

# ==========================================
# Game Definitions
# ==========================================
PIECES = [
    {"name": "Vazir", "moves": (0, 1)},      {"name": "Satrap", "moves": (0, 2)},
    {"name": "Spehbed", "moves": (0, 3)},    {"name": "Rukh", "moves": (0, 4)},
    {"name": "Shah", "moves": (0, 5)},       {"name": "Fers", "moves": (1, 1)},
    {"name": "Knight", "moves": (1, 2)},     {"name": "Camel", "moves": (1, 3)},
    {"name": "Giraffe", "moves": (1, 4)},    {"name": "General", "moves": (1, 5)},
    {"name": "Aspbad", "moves": (2, 2)},     {"name": "Zebra", "moves": (2, 3)},
    {"name": "Gnu", "moves": (2, 4)},        {"name": "Lion", "moves": (2, 5)},
    {"name": "Marzban", "moves": (3, 3)},    {"name": "Antelope", "moves": (3, 4)},
    {"name": "Eland", "moves": (3, 5)},      {"name": "Manticore", "moves": (4, 4)},
    {"name": "Wildebeest", "moves": (4, 5)}, {"name": "Dragon", "moves": (5, 5)}
]

def get_random_color():
    return f"#{random.randint(0, 0xFFFFFF):06x}"

def get_moves(a, b):
    """Returns all relative coordinate moves for a piece defined by (a, b)."""
    moves = set()
    for sx in (-1, 1):
        for sy in (-1, 1):
            moves.add((a * sx, b * sy))
            moves.add((b * sx, a * sy))
    return list(moves)

def generate_spiral():
    """Generates coordinates of a square spiral starting at (0,0)."""
    x, y, dx, dy = 0, 0, 1, 0
    yield x, y
    segment_len = 1
    while True:
        for _ in range(2):
            for _ in range(segment_len):
                x += dx
                y += dy
                yield x, y
            dx, dy = -dy, dx # Turn counter-clockwise
        segment_len += 1

# ==========================================
# Core Simulation Logic
# ==========================================
def run_simulation(players_config, total_moves):
    """Runs the logic simulation and returns the final coordinates of all pieces."""
    total_players = len(players_config)
    occupied = set()
    
    # State tracking
    pieces_by_player = {i: [] for i in range(total_players)}
    
    # Keep a map of squares attacked by each player
    attacked_by = {i: set() for i in range(total_players)}
    search_start = [0] * total_players

    spiral_gen = generate_spiral()
    spiral = []

    def get_spiral(idx):
        while len(spiral) <= idx:
            spiral.append(next(spiral_gen))
        return spiral[idx]

    print(f"Simulating {total_moves} moves...")
    for move in range(total_moves):
        p = move % total_players
        idx = search_start[p]

        while True:
            x, y = get_spiral(idx)

            if (x, y) not in occupied:
                # Check if target cell is attacked by any opponent's pieces
                is_safe = True
                for q in range(total_players):
                    if q != p and (x, y) in attacked_by[q]:
                        is_safe = False
                        break

                if is_safe:
                    # Place piece
                    occupied.add((x, y))
                    pieces_by_player[p].append((x, y))
                    search_start[p] = idx + 1 
                    
                    # Update the threat map for this player's new piece
                    for dx, dy in players_config[p]["moves"]:
                        attacked_by[p].add((x + dx, y + dy))
                    break

            idx += 1

    return pieces_by_player

# ==========================================
# Rendering Logic
# ==========================================
def render_art(players_config, pieces_by_player, marker_type='o'):
    """Takes simulation data and renders the matplotlib figure."""
    print("Rendering board...")
    fig, ax = plt.subplots(figsize=(10, 10))
    fig.set_facecolor('#111111')
    ax.set_facecolor('#111111')
    
    for p, config in enumerate(players_config):
        coords = pieces_by_player[p]
        if coords:
            xs = [c[0] for c in coords]
            ys = [c[1] for c in coords]
            ax.scatter(xs, ys, c=config["color"], label=config["name"], 
                       s=8, marker=marker_type, edgecolors='none')

    ax.set_aspect('equal')
    ax.axis('off') 
    
    leg = ax.legend(loc='upper left', framealpha=0.8, facecolor='black', edgecolor='white')
    for text in leg.get_texts():
        text.set_color("white")
        
    plt.tight_layout()
    return fig

# ==========================================
# CLI Parsing and Execution
# ==========================================
def run_game(players_config, total_moves, save_path=None, keep_open=True):
    """Orchestrates the lifecycle of a single game simulation and export."""
    print("\nPlayer configuration:")
    for p in players_config:
        print(f" {p['piece_index']}. {p['name']} ({p['color']})")

    pieces = run_simulation(players_config, total_moves)
    fig = render_art(players_config, pieces)

    if save_path:
        os.makedirs(os.path.dirname(save_path) or '.', exist_ok=True)
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved art to {save_path}")

    manager = plt.get_current_fig_manager()
    manager.full_screen_toggle()
    
    if keep_open:
        plt.show()
    else:
        plt.show(block=False)
        plt.pause(5)
        
    plt.close(fig)

def get_interactive_config():
    """Prompts the user for configurations."""
    player_count = int(input("Enter number of players (2-20): "))
    config = []
    for i in range(player_count):
        print(f"\nConfiguring Player {i+1}:")
        for idx, piece in enumerate(PIECES):
            print(f"    {idx+1:2}. {piece['name']:12} (moves: {piece['moves']})")
        
        piece_choice = int(input("  Enter piece number: ")) - 1
        color = input("  Color name/hex (default random): ").strip()
        if not color or color.lower() == 'r':
            color = get_random_color()
            
        config.append({
            "player_index": i + 1,
            "piece_index": piece_choice + 1,
            "name": PIECES[piece_choice]["name"],
            "color": color,
            "moves": get_moves(*PIECES[piece_choice]["moves"])
        })
        
    moves_input = input("Number of moves to simulate (default 50000): ")
    return config, int(moves_input) if moves_input else 50000

def parse_manual_args(manual_args):
    """Parses list of strings from the --manual CLI flag."""
    if len(manual_args) < 4:
        raise ValueError("Expected format: --manual <piece1> <color1> <piece2> <color2> ... [moves]")
    
    moves = None
    if len(manual_args) % 2 != 0:
        moves = int(manual_args.pop())

    config = []
    for i in range(0, len(manual_args), 2):
        piece_idx = int(manual_args[i]) - 1
        color = manual_args[i+1].strip()
        if not color or color.lower() in ['r', 'random']:
            color = get_random_color()
            
        config.append({
            "player_index": (i // 2) + 1,
            "piece_index": piece_idx + 1,
            "name": PIECES[piece_idx]["name"],
            "color": color,
            "moves": get_moves(*PIECES[piece_idx]["moves"])
        })
    return config, moves

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulations", type=int, default=1, help="Number of random simulations to run")
    parser.add_argument("--moves", type=int, default=50000, help="Number of moves to simulate")
    parser.add_argument("--saveas", type=str, default=None, help="Filename to save the generated art (e.g., 'art')")
    parser.add_argument("--min_players", type=int, default=2, help="Minimum players for random runs")
    parser.add_argument("--max_players", type=int, default=6, help="Maximum players for random runs")
    parser.add_argument("--manual", nargs="*", type=str, default=None, help="Skip prompts: --manual 1 red 2 blue [moves]")
    parser.add_argument("--pieces", action="store_true", help="Print available pieces and exit")
    args = parser.parse_args()

    if args.pieces:
        print("Available pieces:")
        for i, piece in enumerate(PIECES):
            print(f"{i+1:3}. {piece['name']:12} {piece['moves']}")
        return

    # Mode 1: Multiple Random Simulations
    if args.simulations > 1:
        for sim in range(args.simulations):
            if args.manual is not None and len(args.manual) > 0:
                config, moves_override = parse_manual_args(args.manual)
                moves = moves_override if moves_override else args.moves
                run_game(config, moves, save_path=args.saveas, keep_open=False)
            else:
                print(f"\n=== Simulation {sim+1} ===")
                player_count = random.randint(args.min_players, args.max_players)
                config = []
                for i in range(player_count):
                    choice = random.choice(PIECES)
                    config.append({
                        "player_index": i + 1,
                        "piece_index": PIECES.index(choice) + 1,
                        "name": choice['name'],
                        "color": get_random_color(),
                        "moves": get_moves(*choice["moves"])
                    })
                
                filename = f"{args.saveas}_{int(time.time())}.png" if args.saveas else None
                run_game(config, args.moves, save_path=filename, keep_open=False)

    # Mode 2: Manual Config (CLI Args)
    elif args.manual is not None and len(args.manual) > 0:
        config, moves_override = parse_manual_args(args.manual)
        moves = moves_override if moves_override else args.moves
        run_game(config, moves, save_path=args.saveas, keep_open=True)

    # Mode 3: Interactive Prompt
    else:
        config, moves = get_interactive_config()
        run_game(config, moves, save_path=args.saveas, keep_open=True)

if __name__ == "__main__":
    main()