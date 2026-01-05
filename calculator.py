"""
Simple Calculator for Expense Tracker
Supports basic arithmetic operations and evaluation of expressions.
"""

def calculate(expression):
    try:
        # Only allow safe characters
        allowed = set('0123456789+-*/(). ') 
        if not set(expression).issubset(allowed):
            return "Invalid characters in expression."
        result = eval(expression, {"__builtins__": None}, {})
        return result
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    expr = input("Enter calculation: ")
    print(f"Result: {calculate(expr)}")
