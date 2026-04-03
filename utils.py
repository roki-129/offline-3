import copy
import time
from typing import List, Tuple, Optional

class GameState:
    def __init__(self, rows=9, cols=6):
        self.rows = rows
        self.cols = cols
        self.board = [[{'count': 0, 'player': None} for _ in range(cols)] for _ in range(rows)]
        self.current_player = 'R'  # R for Red, B for Blue
        
    def get_critical_mass(self, row, col):
        """Get critical mass for a cell based on its position"""
        neighbors = 0
        if row > 0: neighbors += 1
        if row < self.rows - 1: neighbors += 1
        if col > 0: neighbors += 1
        if col < self.cols - 1: neighbors += 1
        return neighbors
    
    def is_valid_move(self, row, col, player):
        """Check if a move is valid"""
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return False
        cell = self.board[row][col]
        return cell['count'] == 0 or cell['player'] == player
    
    def get_legal_moves(self, player):
        """Get all legal moves for a player"""
        moves = []
        for row in range(self.rows):
            for col in range(self.cols):
                if self.is_valid_move(row, col, player):
                    moves.append((row, col))
        return moves
    
    def make_move(self, row, col, player):
        """Make a move and handle explosions"""
        if not self.is_valid_move(row, col, player):
            return False
        
        # Place orb
        self.board[row][col]['count'] += 1
        self.board[row][col]['player'] = player
        
        # Handle explosions
        self._handle_explosions()
        
        # Switch player
        self.current_player = 'B' if self.current_player == 'R' else 'R'
        return True
    
    def _handle_explosions(self):
        """Handle chain explosions"""
        exploded = True
        while exploded:
            exploded = False
            for row in range(self.rows):
                for col in range(self.cols):
                    cell = self.board[row][col]
                    if cell['count'] >= self.get_critical_mass(row, col) and cell['count'] > 0:
                        self._explode_cell(row, col)
                        exploded = True
    
    def _explode_cell(self, row, col):
        """Explode a single cell"""
        cell = self.board[row][col]
        player = cell['player']
        critical_mass = self.get_critical_mass(row, col)
        
        # Remove orbs equal to critical mass
        cell['count'] -= critical_mass
        if cell['count'] == 0:
            cell['player'] = None
        
        # Distribute orbs to neighbors
        neighbors = [(row-1, col), (row+1, col), (row, col-1), (row, col+1)]
        for nr, nc in neighbors:
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                self.board[nr][nc]['count'] += 1
                self.board[nr][nc]['player'] = player  # Convert opponent orbs
    
    def is_terminal(self):
        """Check if game is over"""
        red_count = 0
        blue_count = 0
        
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board[row][col]
                if cell['count'] > 0:
                    if cell['player'] == 'R':
                        red_count += 1
                    else:
                        blue_count += 1
        
        # Game is terminal if one player has no orbs (after at least one move each)
        total_orbs = red_count + blue_count
        if total_orbs > 0:
            return red_count == 0 or blue_count == 0
        return False
    
    def get_winner(self):
        """Get the winner of the game"""
        if not self.is_terminal():
            return None
        
        red_count = 0
        blue_count = 0
        
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board[row][col]
                if cell['count'] > 0:
                    if cell['player'] == 'R':
                        red_count += 1
                    else:
                        blue_count += 1
        
        if red_count > 0:
            return 'R'
        elif blue_count > 0:
            return 'B'
        return None
    
    def copy(self):
        """Create a deep copy of the game state"""
        new_state = GameState(self.rows, self.cols)
        new_state.board = copy.deepcopy(self.board)
        new_state.current_player = self.current_player
        return new_state
    
    def count_orbs(self, player):
        """Count total orbs for a player"""
        count = 0
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board[row][col]
                if cell['player'] == player:
                    count += cell['count']
        return count
    
    def count_cells(self, player):
        """Count cells controlled by a player"""
        count = 0
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board[row][col]
                if cell['player'] == player and cell['count'] > 0:
                    count += 1
        return count
    
    def to_string(self):
        """Convert board to string representation for file I/O"""
        result = []
        for row in range(self.rows):
            row_str = []
            for col in range(self.cols):
                cell = self.board[row][col]
                if cell['count'] == 0:
                    row_str.append('0')
                else:
                    row_str.append(f"{cell['count']}{cell['player']}")
            result.append(' '.join(row_str))
        return '\n'.join(result)
    
    def from_string(self, board_str):
        """Load board from string representation"""
        lines = board_str.strip().split('\n')
        for row, line in enumerate(lines):
            cells = line.split()
            for col, cell_str in enumerate(cells):
                if cell_str == '0':
                    self.board[row][col] = {'count': 0, 'player': None}
                else:
                    count = int(cell_str[:-1])
                    player = cell_str[-1]
                    self.board[row][col] = {'count': count, 'player': player}

def read_game_state(filename='gamestate.txt'):
    """Read game state from file"""
    try:
        with open(filename, 'r') as f:
            lines = f.readlines()
        
        header = lines[0].strip()
        board_lines = [line.strip() for line in lines[1:]]
        board_str = '\n'.join(board_lines)
        
        state = GameState()
        state.from_string(board_str)
        
        return header, state
    except FileNotFoundError:
        return None, None

def write_game_state(filename, header, state):
    """Write game state to file"""
    with open(filename, 'w') as f:
        f.write(header + '\n')
        f.write(state.to_string())