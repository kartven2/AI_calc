import tkinter as tk
from tkinter import ttk, messagebox
import ollama
import sympy as sp
import re

def calculate_expression():
    stmnt = input_text.get("1.0", tk.END).strip()
    if not stmnt:
        messagebox.showerror("Error", "Please enter a mathematical expression.")
        return
    result_var.set("Processing with Ollama...")
    root.update()

    system_prompt = """
    You are a strict mathematical parser. Convert the English mathematical problem into a valid,
    evaluable mathematical expression for Python's eval/sympy.
    
    CRITICAL RULES:
    1. You must wrap the final mathematical expression inside <expr> and </expr> tags. 
    2. Do NOT include an equals sign (=) or the final answer.
    3. Do NOT include markdown formatting, backticks, or explanations.
    4. Use standard mathematical operators (+, -, *, /, **, sqrt).
    
    Example Input: What is half of twenty-four plus six squared?
    Example Output: <expr>(24 / 2) + 6**2</expr>
    
    Example Input: Tom has 10 apples and gives 3 away. How many does he have?
    Example Output: <expr>10 - 3</expr>

    Example Input: What is half of twenty-four plus six squared?
    Example Output: Here is the expression: <expr>(24 / 2) + 6**2</expr>
    """

    expression=""
    try:
        response = ollama.chat(
            model="deepseek-r1:70b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": stmnt}
            ]
        )
        raw_output = response['message']['content']
        expression = raw_output.strip()
        match = re.search(r'<expr>(.*?)</expr>', expression, re.DOTALL)
        if match:
            expression = match.group(1).strip()
        else:
            expression = raw_output
        expr = sp.sympify(expression)
        result = float(expr.evalf())
        result_var.set(f"Parsed Expression:\n{raw_output}\n\nResult:\n{result}")
    except Exception as e:
        result_var.set(f"Error during calculation.\nModel Output: '{expression}'\nError: {e}")

root = tk.Tk()
root.title("NLP Math Calculator")
root.geometry("600x400")   
root.configure(bg="#f0f0f0")
root.configure(padx=20, pady=20)

tk.Label(root, text="Enter a mathematical expression in English:", 
         bg="#f0f0f0", font=("Arial", 12, "bold")).pack(anchor="w")

input_text = tk.Text(root, height=5, width=70, font=("Arial", 12))
input_text.pack(pady=10)

calc_button = ttk.Button(root, text="Calculate", command=calculate_expression,
                        style="Green.TButton")
calc_button.pack(pady=10)

result_var = tk.StringVar()
result_var.set("Awaiting input...")
result_label = tk.Label(root, textvariable=result_var, 
                            bg="#f0f0f0", font=("Arial", 12), justify="left", wraplength=550,
                            fg="#333333")
result_label.pack(pady=10)

if __name__ == "__main__":
    root.mainloop()
