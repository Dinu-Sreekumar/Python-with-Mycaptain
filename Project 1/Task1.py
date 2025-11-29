import json
import matplotlib.pyplot as plt
EXPENSE_FILE = 'expenses.json'
DEFAULT_CATEGORIES = ['Food', 'Transport', 'Utilities', 'Entertainment', 'Others']

def load_expenses(filrename: str) -> list:
    try:
        with open(filrename, 'r') as file:
            expenses = json.load(file)
            return expenses
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_expenses(expenses: list, filename: str):
    try:
        with open(filename, 'w') as file:
            json.dump(expenses, file, indent=4)
    except IOError as e:    
        print(f"Error saving data: {filename}:{e}.")


def load_categories(expenses: list) -> list:
    categories = DEFAULT_CATEGORIES[:]
    load_cats= set(expense['category'] for expense in expenses if 'category' in expense)
    for cat in load_cats:
        if cat not in categories:
            categories.append(cat)
    return categories


def Add_Expense(expenses: list, categories: list):
    print("\n--- Add New Expense ---")
    while True:
        try:
            amount_str=input("Enter the amount spent: ").strip()
            amount = float(amount_str)
            if amount <=  0:
                print("Amount must be positive number. Please try again")
            else:
                break
        except ValueError:
            print("Invalid input. Please enter a valid number!")
    while True:
        description =input("Enter a brief description: ").strip()
        if description:
            break
        else:
            print("Input cannot be empty. Please try again.")

    print("\nSelect a category:")
    for i, category in enumerate(categories, 1):
        print(f" {i}. {category}")
    print(f"  {len(categories) +1}. Add new category")

    while True:
        try:
            choice_str= input(f"Enter your choice (1-{len(categories) + 1}): ").strip()
            choice= int(choice_str)
            if 1<= choice <= len(categories):
                selected_category= categories[choice -1]
                break
            elif choice == len(categories) +1:
                while True:
                    new_category_input = input("Enter new category name: ").strip()
                    if new_category_input:
                        selected_category= new_category_input.title()
                        break
                    else:
                        print("Input cannot be empty. Please try again.")
                    
                if selected_category not in categories:
                    categories.append(selected_category)
                    print(f"category '{selected_category}' added.")
                break
            else:
                print(f"Invalid choice. Please enter a number between 1 and {len(categories) + 1}.")
        except ValueError:
            print("Invalid input. Please enter a valid number.")
    new_expense = {
        'amount': amount,
        'description': description,
        'category': selected_category
    }
    
    expenses.append(new_expense)
    print("\nExpense added successfully!")                



def View_Expense(expenses: list):
    print("\n--- Total Expense Summary ---")

    if not expenses:
        print("No expenses recorded yet.")
        return
    total_spending =0
    category_spending = {}
    print("\nAll Expenses:")

    for expense in expenses:
        total_spending += expense['amount']
        category = expense['category']
        category_spending[category] = category_spending.get(category, 0) + expense['amount']
        print(f"  - ${expense['amount']:<7.2f} | {expense['category']:<15} | {expense['description']}")
    print(f"Total Spending: ${total_spending:.2f}")
    print("\nSpending by Category:")
    for category, amount in category_spending.items():
        print(f"  - {category:<15} : ${amount:.2f}")


def view_visualization(expenses: list):
    print("\n--- View Expense Visualization ---")
    
    if not expenses:
        print("No expenses found to visualize.")
        return
    category_spending = {}
    for expense in expenses:
        category = expense['category']
        category_spending[category] = category_spending.get(category, 0) + expense['amount']
    if not category_spending:
        print("No expenses found to visualize.")
        return
    labels = list(category_spending.keys())
    sizes = list(category_spending.values())
    try:
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
        ax.axis('equal')  
        plt.title("Total Expense Distribution")
        plt.show()
    except Exception as e:
        print(f"An error occurred while generating the plot: {e}")

    

def main_menu():
        print("-- Expense Tracker Main Menu ---")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. view expense visualization")
        print("4. Exit")
        
def main():
    expenses = load_expenses(EXPENSE_FILE)
    categories = load_categories(expenses)
    while True:
        main_menu()
        choice = input("Enter your choice (1-4): ").strip()

        if choice == '1':
            Add_Expense(expenses, categories)
            save_expenses(expenses, EXPENSE_FILE)
            
        elif choice == '2':
            View_Expense(expenses)
            
        elif choice == '3':
            view_visualization(expenses)
            
        elif choice == '4':
            print("\nGoodbye! Saving expenses...")
            save_expenses(expenses, EXPENSE_FILE)
            break
     

if __name__ == "__main__":
    main()