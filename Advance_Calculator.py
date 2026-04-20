import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import math


import sympy
from sympy import *
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
from sympy.core import sympify
from sympy.functions import sin, cos, tan, log, ln, sqrt, cbrt, factorial
import mpmath

import re

class SymbolicCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advance Calculator")
        self.root.geometry("500x350")
        self.root.resizable(False, False)
        
        self.expression = ""
        self.history = []
        self.is_scientific = False
        self.angle_mode = "Deg"
        
        self.root.bind("<Key>", self.on_key_press)
        self.root.bind("<Return>", lambda e: self.calculate())
        self.root.bind("<BackSpace>", lambda e: self.backspace())
        self.root.bind("<slash>", lambda e: self.on_slash_key())
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the main UI"""
        # Top menu frame
        self.menu_frame = tk.Frame(self.root, bg="#2c3e50", height=28)
        self.menu_frame.pack(fill=tk.X)
        
        self.mode_btn = tk.Button(self.menu_frame, text="Scientific Calc", 
                                   command=self.toggle_mode, 
                                   bg="black", fg="white", 
                                   font=("Arial", 7, "bold"),
                                   padx=4, pady=1, relief=tk.FLAT)
        self.mode_btn.pack(side=tk.LEFT, padx=2, pady=2)
        
        info_label = tk.Label(self.menu_frame, 
                             text="ENTER=Calc | BK=Del | a-z=Variables", 
                             fg="#ecf0f1", bg="#2c3e50", font=("Arial", 8))
        info_label.pack(side=tk.LEFT, padx=5, pady=2)
        
        menu_btn = tk.Button(self.menu_frame, text="View", 
                            command=self.show_menu, 
                            bg="black", fg="white", 
                            font=("Arial", 7, "bold"),
                            padx=4, pady=1, relief=tk.FLAT)
        menu_btn.pack(side=tk.RIGHT, padx=2, pady=2)
        
        # Main container
        self.main_container = tk.Frame(self.root, bg="#ecf0f1")
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        # Calculator frame
        self.calc_frame = tk.Frame(self.main_container, bg="#2c3e50")
        self.calc_frame.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
        
        # Display - Single only
        self.display = tk.Entry(self.calc_frame, 
                                font=("Arial", 18, "bold"), 
                                bg="#ecf0f1", fg="#2c3e50",
                                justify=tk.RIGHT, 
                                borderwidth=5)
        self.display.pack(fill=tk.X, padx=1, pady=2)
        
        # Buttons frame
        self.buttons_frame = tk.Frame(self.calc_frame, bg="#808080")
        self.buttons_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        self.create_basic_buttons()
        
    def create_basic_buttons(self):
        """Create basic calculator buttons"""
        for widget in self.buttons_frame.winfo_children():
            widget.destroy()
        
        buttons = [
            ["AC", "(", ")", "%", "⌫"],
            ["7", "8", "9", "÷", "√"],
            ["4", "5", "6", "×", "^"],
            ["1", "2", "3", "-", "="],
            ["0", ".", "a", "b", "Hist"],
        ]
        
        for row_idx, row in enumerate(buttons):
            for col_idx, btn_text in enumerate(row):
                is_equal = btn_text == "="
                is_hist = btn_text == "Hist"
                
                # Color: Blue for = and Hist, gray for others
                bg_color = "blue" if (is_equal or is_hist) else "#656464"
                
                btn = tk.Button(self.buttons_frame, text=btn_text,
                               font=("Arial", 15, "bold"),
                               bg=bg_color,
                               fg="white",
                               padx=2, pady=4,
                               relief=tk.FLAT,
                               cursor="hand2",
                               activebackground="#0056b3",
                               activeforeground="white",
                               command=lambda text=btn_text: self.on_button_click(text))
                
                btn.grid(row=row_idx, column=col_idx, sticky="nsew", padx=1, pady=1)
        
        for i in range(5):
            self.buttons_frame.grid_columnconfigure(i, weight=1)
        for i in range(5):
            self.buttons_frame.grid_rowconfigure(i, weight=1)
    
    def create_scientific_buttons(self):
        """Create scientific calculator buttons"""
        for widget in self.buttons_frame.winfo_children():
            widget.destroy()
        
        buttons = [
            ["AC", "π", "e", "%", "⌫"],
            ["sin", "cos", "tan", "log", "ln"],
            ["√", "∛", "^", "!", "÷"],
            ["7", "8", "9", "(", "×"],
            ["4", "5", "6", ")", "-"],
            ["1", "2", "3", "a", "+"],
            ["0", ".", "b", "Hist", "="]
        ]
        
        for row_idx, row in enumerate(buttons):
            for col_idx, btn_text in enumerate(row):
                is_equal = btn_text == "="
                is_hist = btn_text == "Hist"
                
                # Color: Blue for = and Hist, gray for others
                bg_color = "blue" if (is_equal or is_hist) else "#5D5C5C"
                
                btn = tk.Button(self.buttons_frame, text=btn_text,
                               font=("Arial", 15, "bold"),
                               bg=bg_color,
                               fg="white",
                               padx=1, pady=3,
                               relief=tk.FLAT,
                               cursor="hand2",
                               activebackground="#0056b3",
                               activeforeground="white",
                               command=lambda text=btn_text: self.on_button_click(text))
                
                btn.grid(row=row_idx, column=col_idx, sticky="nsew", padx=1, pady=1)
        
        for i in range(5):
            self.buttons_frame.grid_columnconfigure(i, weight=1)
        for i in range(7):
            self.buttons_frame.grid_rowconfigure(i, weight=1)
    
    def on_slash_key(self):
        """Handle / key from keyboard"""
        self.expression += "÷"
        self.display.delete(0, tk.END)
        self.display.insert(0, self.expression)
        return "break"
    
    def on_key_press(self, event):
        """Handle keyboard input - ALL a-z alphabets"""
        char = event.char
        keysym = event.keysym
        
        # Handle / key
        if keysym == "slash" or char == "/":
            self.expression += "÷"
            self.display.delete(0, tk.END)
            self.display.insert(0, self.expression)
            return "break"
        
        # SUPPORT ALL LOWERCASE a-z
        if char.islower() and 'a' <= char <= 'z':
            self.expression += char
            self.display.delete(0, tk.END)
            self.display.insert(0, self.expression)
            return "break"
        
        # SUPPORT ALL UPPERCASE a-z (convert to lowercase)
        if char.isupper() and 'A' <= char <= 'Z':
            self.expression += char.lower()
            self.display.delete(0, tk.END)
            self.display.insert(0, self.expression)
            return "break"
        
        if char.isdigit() or char in "+-×÷*.()πe^!%":
            self.expression += char
            self.display.delete(0, tk.END)
            self.display.insert(0, self.expression)
        elif char == " ":
            return "break"
    
    def on_button_click(self, char):
        """Handle button clicks"""
        if char == "AC":
            self.expression = ""
            self.display.delete(0, tk.END)
        elif char == "⌫":
            self.expression = self.expression[:-1]
            self.display.delete(0, tk.END)
            self.display.insert(0, self.expression)
        elif char == "=":
            self.calculate()
        elif char == "Hist":
            # HIST BUTTON - Show history popup
            self.show_history_popup()
        elif char == "%":
            self.expression += "%"
            self.update_display()
        elif char == "√":
            self.expression += "sqrt("
            self.update_display()
        elif char == "∛":
            self.expression += "cbrt("
            self.update_display()
        elif char == "π":
            self.expression += "pi"
            self.update_display()
        elif char == "e":
            # E BUTTON - Euler's number
            self.expression += "EULER"
            self.update_display_with_e()
        elif char == "sin":
            self.expression += "sin("
            self.update_display()
        elif char == "cos":
            self.expression += "cos("
            self.update_display()
        elif char == "tan":
            self.expression += "tan("
            self.update_display()
        elif char == "log":
            self.expression += "log("
            self.update_display()
        elif char == "ln":
            self.expression += "ln("
            self.update_display()
        elif char == "^":
            self.expression += "**"
            self.update_display()
        elif char == "!":
            self.expression += "!"
            self.update_display()
        # SUPPORT ALL ALPHABETS a-z
        elif char in ["a", "b", "c", "d", "f", "g", "h", "i", "j", "k", "l", "m", 
                     "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z"]:
            self.expression += char
            self.update_display()
        else:
            self.expression += char
            self.update_display()
    
    def update_display(self):
        """Update display"""
        self.display.delete(0, tk.END)
        self.display.insert(0, self.expression)
    
    def update_display_with_e(self):
        """Update display with 'e' shown instead of 'EULER'"""
        self.display.delete(0, tk.END)
        display_text = self.expression.replace("EULER", "e")
        self.display.insert(0, display_text)
    
    def backspace(self):
        """Backspace function"""
        self.expression = self.expression[:-1]
        self.display.delete(0, tk.END)
        self.display.insert(0, self.expression)
        return "break"
    
    def format_result(self, result_str):
        """Format result - NO extra ** or symbols"""
        try:
            result_float = float(result_str)
            if result_float == int(result_float):
                return str(int(result_float))
            else:
                return f"{result_float:.10g}"
        except:
            return result_str
    
    def calculate(self):
        """Calculate symbolic expression with ALL alphabets support"""
        try:
            expr_str = self.expression
            
            if not expr_str:
                return
            
            # SPECIAL HANDLING: If only "EULER" is pressed, return Euler's number
            if expr_str.strip() == "EULER":
                result_str = f"{math.e:.9f}"
                self.add_to_history(f"e={result_str}")
                self.display.delete(0, tk.END)
                self.display.insert(0, result_str)
                self.expression = result_str
                return
            
            # Handle percentage: a%b = a/100*b
            expr_str = re.sub(r'(\d+\.?\d*)%(\d+\.?\d*)', r'(\1/100)*\2', expr_str)
            
            expr_str = expr_str.replace("÷", "/")
            expr_str = expr_str.replace("×", "*")
            expr_str = expr_str.replace("sqrt(", "sqrt(")
            expr_str = expr_str.replace("cbrt(", "cbrt(")
            expr_str = expr_str.replace("sin(", "sin(")
            expr_str = expr_str.replace("cos(", "cos(")
            expr_str = expr_str.replace("tan(", "tan(")
            expr_str = expr_str.replace("log(", "log(")
            expr_str = expr_str.replace("ln(", "ln(")
            expr_str = expr_str.replace("pi", "pi")
            
            # Replace EULER with actual value
            expr_str = expr_str.replace("EULER", str(math.e))
            
            expr_str = re.sub(r'(\d+)!', r'factorial(\1)', expr_str)
            
            transformations = standard_transformations + (implicit_multiplication_application,)
            parsed_expr = parse_expr(expr_str, transformations=transformations)
            
            # Get all variables (a-z)
            variables = parsed_expr.free_symbols
            
            if variables:
                # SYMBOLIC COMPUTATION 
                result = expand(parsed_expr)
                result = collect(result, variables)
                result_str = str(result)
                
                # CLEAN OUTPUT - Replace ** with ^ and remove extra symbols
                result_str = result_str.replace("**", "^")
                # Remove spaces
                result_str = result_str.replace(" ", "")
            else:
                # NUMERIC COMPUTATION
                result = parsed_expr.evalf()
                result_str = str(result)
                result_str = self.format_result(result_str)
            
            # Save to history with 'e' instead of 'EULER'
            display_expr = self.expression.replace("EULER", "e")
            self.add_to_history(f"{display_expr}={result_str}")
            
            self.display.delete(0, tk.END)
            self.display.insert(0, result_str)
            self.expression = result_str
            
        except Exception as e:
            self.display.delete(0, tk.END)
            self.display.insert(0, "Error")
            print(f"Calculation error: {e}")
    
    def add_to_history(self, item):
        """Add to history"""
        timestamp = datetime.now().strftime("%H:%M")
        history_item = f"[{timestamp}] {item}"
        self.history.append(history_item)
    
    def show_history_popup(self):
        """Show history in popup window"""
        if not self.history:
            messagebox.showinfo("History", "No history yet!")
            return
        
        # Create a custom history window
        history_window = tk.Toplevel(self.root)
        history_window.title("History")
        history_window.geometry("350x250")
        history_window.resizable(True, True)
        history_window.minsize(300, 200)
        
        # Create text widget with scrollbar
        text_frame = tk.Frame(history_window, bg="#ecf0f1")
        text_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_widget = tk.Text(text_frame, yscrollcommand=scrollbar.set, 
                             font=("Arial", 10), bg="white", fg="black",
                             relief=tk.SUNKEN, borderwidth=2)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)
        
        # Insert history 
        history_text = "\n".join(reversed(self.history))
        text_widget.insert(tk.END, history_text)
        text_widget.config(state=tk.DISABLED)  # Make read-only
        
        # Button frame with fixed height
        button_frame = tk.Frame(history_window, bg="#ecf0f1", height=50)
        button_frame.pack(fill=tk.X, padx=5, pady=10)
        button_frame.pack_propagate(False)
        
        # Inner frame for buttons
        inner_button_frame = tk.Frame(button_frame, bg="#ecf0f1")
        inner_button_frame.pack(fill=tk.X, expand=True)
        
        # OK button (LEFT side)
        ok_btn = tk.Button(inner_button_frame, text="OK", 
                          command=history_window.destroy,
                          bg="#3498db", fg="white",
                          font=("Arial", 11, "bold"),
                          padx=10, pady=5, relief=tk.FLAT,
                          cursor="hand2")
        ok_btn.pack(side=tk.LEFT, padx=5, pady=5)
    
    def toggle_mode(self):
        """Toggle mode"""
        self.is_scientific = not self.is_scientific
        
        if self.is_scientific:
            self.mode_btn.config(text="Basic")
            self.create_scientific_buttons()
        else:
            self.mode_btn.config(text="Scientific")
            self.create_basic_buttons()
    
    def show_menu(self):
        """Show menu with Clear, Help, and Close buttons"""
        menu_window = tk.Toplevel(self.root)
        menu_window.title("View")
        menu_window.geometry("140x120")
        menu_window.resizable(False, False)
        
        # CLEAR BUTTON - First button
        clear_btn = tk.Button(menu_window, text="Clear History",
                             command=self.clear_all_history,
                             bg="red", fg="white",
                             font=("Arial", 8, "bold"),
                             padx=6, pady=3, relief=tk.FLAT,
                             cursor="hand2")
        clear_btn.pack(pady=2, fill=tk.X, padx=5)
        
        # Help button
        help_btn = tk.Button(menu_window, text="View fun",
                            command=self.show_help,
                            bg="black", fg="white",
                            font=("Arial", 8, "bold"),
                            padx=6, pady=3, relief=tk.FLAT,
                            cursor="hand2")
        help_btn.pack(pady=2, fill=tk.X, padx=5)
        
        # Close button
        close_btn = tk.Button(menu_window, text="Close",
                             command=menu_window.destroy,
                             bg="black", fg="white",
                             font=("Arial", 8, "bold"),
                             padx=6, pady=3, relief=tk.FLAT,
                             cursor="hand2")
        close_btn.pack(pady=2, fill=tk.X, padx=5)
    
    def clear_all_history(self):
        """CLEAR ALL HISTORY - with confirmation"""
        if messagebox.askyesno("Clear History", "Are you sure you want to delete all history?"):
            self.history.clear()
            messagebox.showinfo("Success", "All history cleared successfully!")
    
    def show_help(self):
        """Show help"""
        help_text = """BASIC OPERATIONS:
5*6=30
a+b=a+b
2a+3a=5a
2a*3a=6a
6z*2z=12z
5*a=5a
a+a=2a
5a+4a=9a

PERCENTAGE:
220%10=22

KEYBOARD SHORTCUTS:
ENTER = Calculate
Backspace = Delete
/ = Division
a-z = All variables

SCIENTIFIC MODE:
sin, cos, tan, log, ln
√, ∛, ^, !, π, e

HISTORY:
Click 'View' button
'Clear History' in Clear Hist button
deletes all history"""
        messagebox.showinfo("Help", help_text)

if __name__ == "__main__":
    root = tk.Tk()
    app = SymbolicCalculator(root)
    root.mainloop()
    