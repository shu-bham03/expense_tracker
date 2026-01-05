
"""
Smart Expense Tracker CLI
Full-featured CLI: Add, list, filter expenses
"""
import csv
import argparse
from datetime import datetime
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'expenses.csv')
FIELDS = ['Date', 'Category', 'Amount', 'Description', 'Type']
CATEGORIES = ['Food', 'Travel', 'Utilities', 'Shopping', 'Health', 'Other']

def add_expense(date, category, amount, description):
    with open(DATA_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([date, category, amount, description, 'Expense'])
    print("Expense added successfully.")

def add_saving(date, amount, description):
    with open(DATA_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([date, 'Saving', amount, description, 'Saving'])
    print("Saving added successfully.")

def spend_from_saving(date, amount, description):
    with open(DATA_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([date, 'Saving', -amount, description, 'SpentFromSaving'])
    print("Spent from saving recorded.")

def list_expenses(filter_category=None, filter_date=None, keyword=None):
    with open(DATA_FILE, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        print(f"{'Date':<12} {'Category':<10} {'Amount':<8} {'Type':<12} Description")
        print("-"*65)
        for row in reader:
            if filter_category and row['Category'] != filter_category:
                continue
            if filter_date and row['Date'] != filter_date:
                continue
            if hasattr(list_expenses, 'filter_year') and list_expenses.filter_year:
                try:
                    year = int(row['Date'].split('-')[0])
                    if year != list_expenses.filter_year:
                        continue
                except Exception:
                    continue
            if hasattr(list_expenses, 'filter_type') and list_expenses.filter_type:
                if row.get('Type') != list_expenses.filter_type:
                    continue
            if keyword and keyword.lower() not in row['Description'].lower():
                continue
            print(f"{row['Date']:<12} {row['Category']:<10} {row['Amount']:<8} {row.get('Type',''):<12} {row['Description']}")

def main():
    parser = argparse.ArgumentParser(description="Smart Expense Tracker CLI")
    subparsers = parser.add_subparsers(dest='command')

    # Add expense
    add_parser = subparsers.add_parser('add', help='Add a new expense')
    add_parser.add_argument('-c', '--category', required=True, choices=CATEGORIES, help='Select a category or choose Other for custom')
    add_parser.add_argument('--custom-category', default=None, help='If category is Other, specify your custom category name')
    add_parser.add_argument('-a', '--amount', required=True, type=float)
    add_parser.add_argument('-d', '--description', default='')
    add_parser.add_argument('--date', default=datetime.now().strftime('%Y-%m-%d'))
    add_parser.add_argument('--year', type=int, default=None, help='Year of the expense (for filtering and reporting)')

    # Add saving
    saving_parser = subparsers.add_parser('add-saving', help='Add a saving record')
    saving_parser.add_argument('-a', '--amount', required=True, type=float)
    saving_parser.add_argument('-d', '--description', default='')
    saving_parser.add_argument('--date', default=datetime.now().strftime('%Y-%m-%d'))
    saving_parser.add_argument('--year', type=int, default=None, help='Year of the saving')

    # Spend from saving
    spend_parser = subparsers.add_parser('spend-saving', help='Record spending from savings')
    spend_parser.add_argument('-a', '--amount', required=True, type=float)
    spend_parser.add_argument('-d', '--description', default='')
    spend_parser.add_argument('--date', default=datetime.now().strftime('%Y-%m-%d'))
    spend_parser.add_argument('--year', type=int, default=None, help='Year of the spending')

    # List expenses/savings
    list_parser = subparsers.add_parser('list', help='List expenses/savings')
    list_parser.add_argument('-c', '--category', choices=CATEGORIES + ['Saving'])
    list_parser.add_argument('--date')
    list_parser.add_argument('--year', type=int, help='Filter by year')
    list_parser.add_argument('-k', '--keyword')
    list_parser.add_argument('--type', choices=['Expense', 'Saving', 'SpentFromSaving'], help='Filter by record type')

    args = parser.parse_args()

    if args.command == 'add':
        category = args.category
        if category == 'Other' and args.custom_category:
            category = args.custom_category
        date = args.date
        if args.year:
            try:
                dt = datetime.strptime(date, '%Y-%m-%d')
                date = dt.replace(year=args.year).strftime('%Y-%m-%d')
            except Exception:
                pass
        add_expense(date, category, args.amount, args.description)
    elif args.command == 'add-saving':
        date = args.date
        if args.year:
            try:
                dt = datetime.strptime(date, '%Y-%m-%d')
                date = dt.replace(year=args.year).strftime('%Y-%m-%d')
            except Exception:
                pass
        add_saving(date, args.amount, args.description)
    elif args.command == 'spend-saving':
        date = args.date
        if args.year:
            try:
                dt = datetime.strptime(date, '%Y-%m-%d')
                date = dt.replace(year=args.year).strftime('%Y-%m-%d')
            except Exception:
                pass
        spend_from_saving(date, args.amount, args.description)
    elif args.command == 'list':
        # Pass year/type to list_expenses using function attribute
        list_expenses.filter_year = args.year
        list_expenses.filter_type = args.type
        list_expenses(args.category, args.date, args.keyword)
        if hasattr(list_expenses, 'filter_year'):
            delattr(list_expenses, 'filter_year')
        if hasattr(list_expenses, 'filter_type'):
            delattr(list_expenses, 'filter_type')
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
