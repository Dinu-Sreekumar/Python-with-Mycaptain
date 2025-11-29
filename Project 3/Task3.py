""" Before I start, I wanna thank You Captian for amazing month.
    I knew python but still did this for certification.
    But you helped me refresh my memory of all the theories.
    Hope you do great in rest of your life.
 """
# --- Imports ---
import json
import os
import datetime
from typing import List, Dict, Optional
import pandas as pd
import matplotlib.pyplot as plt
from tabulate import tabulate

# --- Constants ---
DATA_FILE = "expenses.json"
DEFAULT_CATEGORIES = ["Groceries", "Transportation", "Entertainment", "Utilities", "Food", "Health"]

# --- Classes ---

class Expense:
    def __init__(self, amount: float, category: str, description: str, date: str):
        self.amount = amount
        self.category = category
        self.description = description
        self.date = date

    def to_dict(self):
        return {
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "date": self.date
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["amount"], data["category"], data["description"], data["date"])

class CategoryManager:
    def __init__(self, categories: List[str]):
        self.categories = categories
        self.budgets = {} # Format: {category: amount}

    def add_category(self, category: str):
        if category not in self.categories:
            self.categories.append(category)
            print(f"Category '{category}' added.")
        else:
            print(f"Category '{category}' already exists.")

    def remove_category(self, category: str):
        if category in self.categories:
            self.categories.remove(category)
            print(f"Category '{category}' removed.")
        else:
            print(f"Category '{category}' not found.")

    def edit_category(self, old_name: str, new_name: str):
        if old_name in self.categories:
            index = self.categories.index(old_name)
            self.categories[index] = new_name
            # Also update budgets if exists
            if old_name in self.budgets:
                self.budgets[new_name] = self.budgets.pop(old_name)
            print(f"Category '{old_name}' renamed to '{new_name}'.")
        else:
            print(f"Category '{old_name}' not found.")

    def set_budget(self, category: str, amount: float):
        if category in self.categories:
            self.budgets[category] = amount
            print(f"Budget for '{category}' set to {amount}.")
        else:
            print(f"Category '{category}' does not exist.")

    def check_budget(self, category: str, current_spending: float):
        if category in self.budgets:
            limit = self.budgets[category]
            if current_spending > limit:
                print(f"⚠️ WARNING: You have exceeded your budget for '{category}'! (Limit: {limit}, Spent: {current_spending})")
            elif current_spending > limit * 0.9:
                 print(f"⚠️ CAUTION: You are close to your budget for '{category}'. (Limit: {limit}, Spent: {current_spending})")

class ExpenseTracker:
    def __init__(self):
        self.expenses: List[Expense] = []
        self.category_manager = CategoryManager(DEFAULT_CATEGORIES.copy())
        self.load_data()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r') as f:
                    data = json.load(f)
                    self.expenses = [Expense.from_dict(e) for e in data.get("expenses", [])]
                    self.category_manager.categories = data.get("categories", DEFAULT_CATEGORIES.copy())
                    self.category_manager.budgets = data.get("budgets", {})
            except (json.JSONDecodeError, KeyError):
                print("Error loading data. Starting with fresh data.")
        else:
            print("No existing data found. Starting fresh.")

    def save_data(self):
        data = {
            "expenses": [e.to_dict() for e in self.expenses],
            "categories": self.category_manager.categories,
            "budgets": self.category_manager.budgets
        }
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
        print("Data saved successfully.")

    def add_expense(self):
        print("\n--- Add New Expense ---")
        try:
            amount = float(input("Enter amount: "))
            if amount <= 0:
                print("Amount must be positive.")
                return

            print("Select a Category:")
            for i, cat in enumerate(self.category_manager.categories, 1):
                print(f"{i}. {cat}")
            
            cat_choice = input("Enter category number (or type a new category name): ")
            
            if cat_choice.isdigit():
                idx = int(cat_choice) - 1
                if 0 <= idx < len(self.category_manager.categories):
                    category = self.category_manager.categories[idx]
                else:
                    print("Invalid category number.")
                    return
            else:
                # Treat as new category or custom input
                category = cat_choice.strip()
                if category and category not in self.category_manager.categories:
                     add_new = input(f"Category '{category}' does not exist. Add it? (y/n): ").lower()
                     if add_new == 'y':
                         self.category_manager.add_category(category)
                     else:
                         print("Operation cancelled.")
                         return
                elif not category:
                    print("Category cannot be empty.")
                    return

            description = input("Enter description: ")
            date_str = input("Enter date (YYYY-MM-DD) [Leave empty for today]: ")
            if not date_str:
                date_str = datetime.date.today().strftime("%Y-%m-%d")
            else:
                try:
                    datetime.datetime.strptime(date_str, "%Y-%m-%d")
                except ValueError:
                    print("Invalid date format. Using today's date.")
                    date_str = datetime.date.today().strftime("%Y-%m-%d")

            expense = Expense(amount, category, description, date_str)
            self.expenses.append(expense)
            
            # Check budget
            total_cat_spend = sum(e.amount for e in self.expenses if e.category == category)
            self.category_manager.check_budget(category, total_cat_spend)
            
            print("Expense added successfully!")
            self.save_data()

        except ValueError:
            print("Invalid input. Please enter numeric values for amount.")

    def view_expenses(self):
        if not self.expenses:
            print("No expenses recorded yet.")
            return

        data = [[e.date, e.category, e.description, e.amount] for e in self.expenses]
        headers = ["Date", "Category", "Description", "Amount"]
        print("\n--- All Expenses ---")
        print(tabulate(data, headers=headers, tablefmt="grid"))

    def view_summaries(self):
        if not self.expenses:
            print("No data to summarize.")
            return

        df = pd.DataFrame([e.to_dict() for e in self.expenses])
        df['amount'] = pd.to_numeric(df['amount'])

        print("\n--- Financial Summary ---")
        total_spending = df['amount'].sum()
        print(f"Total Spending: ${total_spending:.2f}")
        
        avg_spending = df['amount'].mean()
        print(f"Average Expense: ${avg_spending:.2f}")

        print("\n--- Category Breakdown ---")
        cat_stats = df.groupby('category')['amount'].agg(['sum', 'count', 'mean'])
        cat_stats['percentage'] = (cat_stats['sum'] / total_spending) * 100
        print(tabulate(cat_stats, headers=["Category", "Total", "Count", "Average", "% of Total"], tablefmt="simple"))

        highest_cat = cat_stats['sum'].idxmax()
        lowest_cat = cat_stats['sum'].idxmin()
        print(f"\nHighest Spending Category: {highest_cat} (${cat_stats.loc[highest_cat, 'sum']:.2f})")
        print(f"Lowest Spending Category: {lowest_cat} (${cat_stats.loc[lowest_cat, 'sum']:.2f})")

        # Graphical Representation
        plot_choice = input("\nGenerate chart? (y/n): ").lower()
        if plot_choice == 'y':
            self.generate_charts(df)

    def generate_charts(self, df):
        try:
            # Pie Chart
            cat_sums = df.groupby('category')['amount'].sum()
            plt.figure(figsize=(10, 5))
            
            plt.subplot(1, 2, 1)
            plt.pie(cat_sums, labels=cat_sums.index, autopct='%1.1f%%', startangle=140)
            plt.title('Expenses by Category')

            # Bar Chart
            plt.subplot(1, 2, 2)
            cat_sums.plot(kind='bar', color='skyblue')
            plt.title('Total Spending per Category')
            plt.ylabel('Amount')
            plt.xlabel('Category')
            plt.tight_layout()
            
            plt.show()
            print("Charts generated.")
        except Exception as e:
            print(f"Could not generate charts: {e}")

    def manage_categories(self):
        while True:
            print("\n--- Manage Categories ---")
            print("1. View Categories")
            print("2. Add Category")
            print("3. Edit Category")
            print("4. Remove Category")
            print("5. Set Category Budget")
            print("6. Back to Main Menu")
            
            choice = input("Enter choice: ")
            
            if choice == '1':
                print("Current Categories:", ", ".join(self.category_manager.categories))
                if self.category_manager.budgets:
                    print("Budgets:", self.category_manager.budgets)
            elif choice == '2':
                name = input("Enter new category name: ")
                self.category_manager.add_category(name)
                self.save_data()
            elif choice == '3':
                old = input("Enter category to rename: ")
                new = input("Enter new name: ")
                self.category_manager.edit_category(old, new)
                # Update expenses with old category name
                for exp in self.expenses:
                    if exp.category == old:
                        exp.category = new
                self.save_data()
            elif choice == '4':
                name = input("Enter category to remove: ")
                self.category_manager.remove_category(name)
                self.save_data()
            elif choice == '5':
                name = input("Enter category name: ")
                try:
                    amount = float(input("Enter budget limit: "))
                    self.category_manager.set_budget(name, amount)
                    self.save_data()
                except ValueError:
                    print("Invalid amount.")
            elif choice == '6':
                break
            else:
                print("Invalid choice.")

    def run(self):
        while True:
            print("\n=== Expense Tracker Enhanced ===")
            print("1. Add Expense")
            print("2. View Expenses")
            print("3. View Summaries & Stats")
            print("4. Manage Categories")
            print("5. Exit")
            
            choice = input("Enter your choice: ")
            
            if choice == '1':
                self.add_expense()
            elif choice == '2':
                self.view_expenses()
            elif choice == '3':
                self.view_summaries()
            elif choice == '4':
                self.manage_categories()
            elif choice == '5':
                self.save_data()
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")

if __name__ == "__main__":
    app = ExpenseTracker()
    app.run()