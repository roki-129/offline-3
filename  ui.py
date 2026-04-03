import tkinter as tk
from tkinter import messagebox, ttk
import time
import threading
from utils import GameState, read_game_state, write_game_state

class ChainReactionUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Chain Reaction Game")
        self.root.geometry("800x700")
        self.root.configure(bg='black')
        
        self.game_state = GameState()
        self.game_mode = 'human_vs_ai'  # 'human_vs_ai', 'ai_vs_ai', 'human_vs_human'
        self.human_player = 'R'  # Human plays as Red
        self.ai_player = 'B'    # AI plays as Blue
        self.game_running = False
        self.waiting_for_ai = False
        
        self.setup_ui()
        self.update_display()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_label = tk.Label(self.root, text="Chain Reaction", 
                              font=('Arial', 24, 'bold'), fg='white', bg='black')
        title_label.pack(pady=10)
        
        # Game mode selection
        mode_frame = tk.Frame(self.root, bg='black')
        mode_frame.pack(pady=5)
        
        tk.Label(mode_frame, text="Game Mode:", font=('Arial', 12), 
                fg='white', bg='black').pack(side=tk.LEFT)
        
        self.mode_var = tk.StringVar(value='human_vs_ai')
        modes = [('Human vs AI', 'human_vs_ai'), 
                ('AI vs AI', 'ai_vs_ai'), 
                ('Human vs Human', 'human_vs_human')]
        
        for text, mode in modes:
            tk.Radiobutton(mode_frame, text=text, variable=self.mode_var, 
                          value=mode, fg='white', bg='black', 
                          selectcolor='gray', command=self.change_mode).pack(side=tk.LEFT, padx=5)
        
        # Control buttons
        button_frame = tk.Frame(self.root, bg='black')
        button_frame.pack(pady=10)
        
        self.start_button = tk.Button(button_frame, text="Start Game", 
                                     command=self.start_game, font=('Arial', 12),
                                     bg='green', fg='white', width=12)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.reset_button = tk.Button(button_frame, text="Reset Game", 
                                     command=self.reset_game, font=('Arial', 12),
                                     bg='red', fg='white', width=12)
        self.reset_button.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = tk.Label(self.root, text="Click Start Game to begin", 
                                    font=('Arial', 14), fg='white', bg='black')
        self.status_label.pack(pady=5)
        
        # Game board
        self.board_frame = tk.Frame(self.root, bg='black')
        self.board_frame.pack(pady=20)
        
        self.cells = []
        for row in range(9):
            cell_row = []
            for col in range(6):
                cell = tk.Button(self.board_frame, width=8, height=4,
                               font=('Arial', 12, 'bold'),
                               command=lambda r=row, c=col: self.cell_clicked(r, c))
                cell.grid(row=row, column=col, padx=1, pady=1)
                cell_row.append(cell)
            self.cells.append(cell_row)
        
        # Player info
        info_frame = tk.Frame(self.root, bg='black')
        info_frame.pack(pady=10)
        
        self.red_info = tk.Label(info_frame, text="Red: 0 orbs", 
                                font=('Arial', 12), fg='red', bg='black')
        self.red_info.pack(side=tk.LEFT, padx=20)
        
        self.blue_info = tk.Label(info_frame, text="Blue: 0 orbs", 
                                 font=('Arial', 12), fg='blue', bg='black')
        self.blue_info.pack(side=tk.LEFT, padx=20)
    
    def change_mode(self):
        """Handle game mode change"""
        self.game_mode = self.mode_var.get()
        if self.game_running:
            self.reset_game()
    
    def start_game(self):
        """Start a new game"""
        self.game_running = True
        self.game_state = GameState()
        self.game_state.current_player = 'R'
        
        # Initialize game state file
        write_game_state('gamestate.txt', 'Human Move:', self.game_state)
        
        self.start_button.config(state='disabled')
        self.update_display()
        
        if self.game_mode == 'ai_vs_ai':
            self.status_label.config(text="AI vs AI Game Started")
            # Start AI vs AI in a separate thread
            threading.Thread(target=self.ai_vs_ai_game, daemon=True).start()
        elif self.game_mode == 'human_vs_ai':
            self.status_label.config(text="Your turn (Red)")
        else:  # human_vs_human
            self.status_label.config(text="Red player's turn")
    
    def reset_game(self):
        """Reset the game"""
        self.game_running = False
        self.waiting_for_ai = False
        self.game_state = GameState()
        self.start_button.config(state='normal')
        self.update_display()
        self.status_label.config(text="Click Start Game to begin")
    
    def cell_clicked(self, row, col):
        """Handle cell click"""
        if not self.game_running or self.waiting_for_ai:
            return
        
        current_player = self.game_state.current_player
        
        # Check if human should play
        if self.game_mode == 'human_vs_ai' and current_player != self.human_player:
            return
        
        if self.game_state.is_valid_move(row, col, current_player):
            # Make move
            self.game_state.make_move(row, col, current_player)
            self.update_display()
            
            # Check for game over
            if self.game_state.is_terminal():
                self.game_over()
                return
            
            # Update file and wait for AI response
            if self.game_mode == 'human_vs_ai':
                write_game_state('gamestate.txt', 'Human Move:', self.game_state)
                self.waiting_for_ai = True
                self.status_label.config(text="AI is thinking...")
                
                # Wait for AI response in separate thread
                threading.Thread(target=self.wait_for_ai_response, daemon=True).start()
            else:  # human_vs_human
                player_name = "Red" if current_player == 'R' else "Blue"
                next_player = "Blue" if current_player == 'R' else "Red"
                self.status_label.config(text=f"{next_player} player's turn")
    
    def wait_for_ai_response(self):
        """Wait for AI to make a move"""
        max_wait = 30  # Maximum wait time in seconds
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                header, new_state = read_game_state('gamestate.txt')
                if header and header.strip() == 'AI Move:':
                    # AI has made a move
                    self.game_state = new_state
                    self.waiting_for_ai = False
                    
                    # Update UI in main thread
                    self.root.after(0, self.ai_move_received)
                    return
            except:
                pass
            
            time.sleep(0.1)
        
        # Timeout
        self.root.after(0, self.ai_timeout)
    
    def ai_move_received(self):
        """Handle AI move received"""
        self.update_display()
        
        if self.game_state.is_terminal():
            self.game_over()
        else:
            self.status_label.config(text="Your turn (Red)")
    
    def ai_timeout(self):
        """Handle AI timeout"""
        self.waiting_for_ai = False
        self.status_label.config(text="AI timeout - your turn (Red)")
    
    def ai_vs_ai_game(self):
        """Run AI vs AI game"""
        while self.game_running and not self.game_state.is_terminal():
            current_player = self.game_state.current_player
            
            # Write current state
            header = 'Human Move:' if current_player == 'R' else 'AI Move:'
            write_game_state('gamestate.txt', header, self.game_state)
            
            # Wait for AI response
            time.sleep(2)  # Give AI time to respond
            
            try:
                _, new_state = read_game_state('gamestate.txt')
                if new_state:
                    self.game_state = new_state
                    self.root.after(0, self.update_display)
                    
                    if self.game_state.is_terminal():
                        self.root.after(0, self.game_over)
                        break
            except:
                pass
            
            time.sleep(1)  # Pause between moves
    
    def update_display(self):
        """Update the game display"""
        # Update board cells
        for row in range(9):
            for col in range(6):
                cell = self.game_state.board[row][col]
                button = self.cells[row][col]
                
                if cell['count'] == 0:
                    button.config(text='', bg='lightgray', fg='black')
                else:
                    count = cell['count']
                    player = cell['player']
                    color = 'red' if player == 'R' else 'blue'
                    text_color = 'white' if color == 'red' else 'white'
                    button.config(text=str(count), bg=color, fg=text_color)
        
        # Update player info
        red_orbs = self.game_state.count_orbs('R')
        blue_orbs = self.game_state.count_orbs('B')
        self.red_info.config(text=f"Red: {red_orbs} orbs")
        self.blue_info.config(text=f"Blue: {blue_orbs} orbs")
    
    def game_over(self):
        """Handle game over"""
        self.game_running = False
        winner = self.game_state.get_winner()
        
        if winner:
            winner_name = "Red" if winner == 'R' else "Blue"
            message = f"{winner_name} wins!"
            self.status_label.config(text=message)
            messagebox.showinfo("Game Over", message)
        else:
            self.status_label.config(text="Game ended in a draw!")
            messagebox.showinfo("Game Over", "Game ended in a draw!")
        
        self.start_button.config(state='normal')
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

def main():
    """Main function to run the UI"""
    app = ChainReactionUI()
    app.run()

if __name__ == "__main__":
    main()