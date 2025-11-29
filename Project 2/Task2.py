"""
Required libraries:
pandas
openpyxl
matplotlib
"""

import datetime
import os
import pandas as pd
import matplotlib.pyplot as plt

class ExpenseTracker:
    def __init__(self):
        self.expenses = []
        self.categories = {"Groceries", "Transportation", "Entertainment", "Utilities", "Rent", "Other"}
        self.budgets = {}

    def add_expense(self):
        print("\n--- Add New Expense ---")
        try:
            amount = float(input("Enter amount: "))
            if amount < 0:
                print("Amount cannot be negative.")
                return

            description = input("Enter description: ").strip()
            if not description:
                print("Description cannot be empty.")
                return

            date_str = input("Enter date (YYYY-MM-DD) [Leave empty for today]: ").strip()
            if not date_str:
                date = datetime.date.today()
            else:
                try:
                    date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
                except ValueError:
                    print("Invalid date format. Please use YYYY-MM-DD.")
                    return

            print("\nSelect Category:")
            cat_list = sorted(list(self.categories))
            for i, cat in enumerate(cat_list, 1):
                print(f"{i}. {cat}")
            print(f"{len(cat_list) + 1}. Add New Category")

            choice = input("Enter choice: ").strip()
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(cat_list):
                    category = cat_list[idx]
                elif idx == len(cat_list):
                    new_cat = input("Enter new category name: ").strip()
                    if new_cat:
                        self.categories.add(new_cat)
                        category = new_cat
                    else:
                        print("Category name cannot be empty.")
                        return
                else:
                    print("Invalid choice.")
                    return
            else:
                # Allow typing the category name directly if it exists
                if choice in self.categories:
                    category = choice
                else:
                    print("Invalid category selection.")
                    return

            expense = {
                "amount": amount,
                "description": description,
                "date": date,
                "category": category
            }
            self.expenses.append(expense)
            print("Expense added successfully!")
            
            # Check budget
            self.check_budget(category)

        except ValueError:
            print("Invalid input. Please enter numeric values for amount.")

    def edit_expense(self):
        print("\n--- Edit Expense ---")
        if not self.expenses:
            print("No expenses to edit.")
            return

        self.list_expenses()
        try:
            idx = int(input("Enter the ID of the expense to edit: ")) - 1
            if 0 <= idx < len(self.expenses):
                expense = self.expenses[idx]
                print(f"Editing: {expense['date']} - {expense['description']} - {expense['amount']}")
                
                new_amount_str = input(f"Enter new amount ({expense['amount']}): ").strip()
                if new_amount_str:
                    expense['amount'] = float(new_amount_str)
                
                new_desc = input(f"Enter new description ({expense['description']}): ").strip()
                if new_desc:
                    expense['description'] = new_desc
                
                new_date_str = input(f"Enter new date ({expense['date']}): ").strip()
                if new_date_str:
                    try:
                        expense['date'] = datetime.datetime.strptime(new_date_str, "%Y-%m-%d").date()
                    except ValueError:
                        print("Invalid date format. Keeping original date.")

                # Category editing could be added here, but keeping it simple for now
                print("Expense updated successfully!")
            else:
                print("Invalid ID.")
        except ValueError:
            print("Invalid input.")

    def delete_expense(self):
        print("\n--- Delete Expense ---")
        if not self.expenses:
            print("No expenses to delete.")
            return

        self.list_expenses()
        try:
            idx = int(input("Enter the ID of the expense to delete: ")) - 1
            if 0 <= idx < len(self.expenses):
                removed = self.expenses.pop(idx)
                print(f"Deleted expense: {removed['description']} - {removed['amount']}")
            else:
                print("Invalid ID.")
        except ValueError:
            print("Invalid input.")

    def list_expenses(self):
        if not self.expenses:
            print("No expenses recorded.")
            return
        
        print(f"\n{'ID':<5} {'Date':<12} {'Category':<15} {'Amount':<10} {'Description'}")
        print("-" * 60)
        for i, exp in enumerate(self.expenses, 1):
            print(f"{i:<5} {exp['date']} {exp['category']:<15} {exp['amount']:<10.2f} {exp['description']}")

    def list_last_50_expenses(self):
        if not self.expenses:
            print("No expenses recorded.")
            return
        
        # Determine start index for the last 50 items
        start_index = max(0, len(self.expenses) - 50)
        recent_expenses = self.expenses[start_index:]
        
        print(f"\n--- Last 50 Expenses ---")
        print(f"{'ID':<5} {'Date':<12} {'Category':<15} {'Amount':<10} {'Description'}")
        print("-" * 60)
        for i, exp in enumerate(recent_expenses, start_index + 1):
            print(f"{i:<5} {exp['date']} {exp['category']:<15} {exp['amount']:<10.2f} {exp['description']}")

    def export_to_excel(self):

        if not self.expenses:
            print("No data to export.")
            return
        
        try:
            df = pd.DataFrame(self.expenses)
            # Ensure date is formatted correctly in Excel
            df['date'] = pd.to_datetime(df['date'])
            
            filename = "expenses.xlsx"
            df.to_excel(filename, index=False)
            print(f"Data exported successfully to {os.path.abspath(filename)}")
        except Exception as e:
            print(f"Error exporting to Excel: {e}")

    def show_summary(self):
        if not self.expenses:
            print("No data for summary.")
            return

        df = pd.DataFrame(self.expenses)
        total_spending = df['amount'].sum()
        print(f"\n--- Expense Summary ---")
        print(f"Total Spending: ${total_spending:.2f}")

        print("\nSpending by Category:")
        category_group = df.groupby('category')['amount'].sum()
        print(category_group)

        print("\nAverage Spending:")
        print(f"Average per transaction: ${df['amount'].mean():.2f}")
        
        # Simple daily average (total / distinct days)
        unique_days = df['date'].nunique()
        if unique_days > 0:
            print(f"Average Daily Spending: ${total_spending / unique_days:.2f}")

        highest = df.loc[df['amount'].idxmax()]
        lowest = df.loc[df['amount'].idxmin()]
        print(f"\nHighest Expense: {highest['amount']} ({highest['description']})")
        print(f"Lowest Expense: {lowest['amount']} ({lowest['description']})")

    def set_budget(self):
        print("\n--- Set Budget ---")
        cat_list = sorted(list(self.categories))
        for i, cat in enumerate(cat_list, 1):
            print(f"{i}. {cat}")
        
        try:
            choice = int(input("Select category to set budget for: ")) - 1
            if 0 <= choice < len(cat_list):
                category = cat_list[choice]
                limit = float(input(f"Enter budget limit for {category}: "))
                self.budgets[category] = limit
                print(f"Budget set for {category}: ${limit:.2f}")
            else:
                print("Invalid choice.")
        except ValueError:
            print("Invalid input.")

    def check_budget(self, category):
        if category in self.budgets:
            df = pd.DataFrame(self.expenses)
            current_total = df[df['category'] == category]['amount'].sum()
            
            limit = self.budgets[category]
            if current_total > limit:
                print(f"\n[WARNING] You have exceeded your budget for {category}!")
                print(f"Limit: ${limit:.2f}, Current: ${current_total:.2f}")

    def search_expenses(self):
        print("\n--- Search Expenses ---")
        keyword = input("Enter keyword or date (YYYY-MM-DD): ").strip().lower()
        found = []
        for exp in self.expenses:
            # Convert date to string for searching
            date_str = str(exp['date'])
            if (keyword in exp['description'].lower() or 
                keyword in exp['category'].lower() or 
                keyword in date_str):
                found.append(exp)
        
        if found:
            print(f"\nFound {len(found)} matches:")
            for exp in found:
                print(f"{exp['date']} - {exp['category']} - {exp['amount']} - {exp['description']}")
        else:
            print("No matches found.")

    def visualize_expenses(self):

        if not self.expenses:
            print("No data to visualize.")
            return
        
        df = pd.DataFrame(self.expenses)
        category_group = df.groupby('category')['amount'].sum()
        
        plt.figure(figsize=(10, 6))
        category_group.plot(kind='bar', color='skyblue')
        plt.title('Expenses by Category')
        plt.xlabel('Category')
        plt.ylabel('Amount')
        plt.xticks(rotation=45)
        plt.tight_layout()
        print("Displaying graph...")
        plt.show()

def main():
    tracker = ExpenseTracker()
    
    while True:
        print("\n=== Expense Tracker Menu ===")
        print("1. Add Expense")
        print("2. List Expenses")
        print("3. Edit Expense")
        print("4. Delete Expense")
        print("5. Show Last 50 Expenses")
        print("6. Show Summary & Analysis")
        print("7. Set Budget")
        print("8. Search Expenses")
        print("9. Visualize Data")
        print("10. Export to Excel")
        print("0. Exit")
        
        choice = input("Enter your choice: ").strip()
        
        if choice == '1':
            tracker.add_expense()
        elif choice == '2':
            tracker.list_expenses()
        elif choice == '3':
            tracker.edit_expense()
        elif choice == '4':
            tracker.delete_expense()
        elif choice == '5':
            tracker.list_last_50_expenses()
        elif choice == '6':
            tracker.show_summary()
        elif choice == '7':
            tracker.set_budget()
        elif choice == '8':
            tracker.search_expenses()
        elif choice == '9':
            tracker.visualize_expenses()
        elif choice == '10':
            tracker.export_to_excel()
        elif choice == '0':
            print("Exiting Expense Tracker. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
