"""
Flask Web App for Smart Expense Tracker
"""

from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import csv
import os
import plotly.graph_objects as go
import plotly.express as px
import plotly.io as pio

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'expenses.csv')


@app.route('/', methods=['GET'])
def dashboard():
    df = pd.read_csv(DATA_FILE)
    df['Date'] = pd.to_datetime(df['Date'])
    # Ensure Type column exists
    if 'Type' not in df.columns:
        df['Type'] = df.apply(lambda row: 'Expense', axis=1)
    years = sorted(df['Date'].dt.year.unique()) if not df.empty else []
    selected_year = request.args.get('filter_year', '')
    selected_type = request.args.get('filter_type', '')
    search_query = request.args.get('search', '')
    # Filtering
    if selected_year:
        try:
            selected_year = int(selected_year)
            df = df[df['Date'].dt.year == selected_year]
        except Exception:
            selected_year = ''
    if selected_type:
        df = df[df['Type'] == selected_type]
    if search_query:
        df = df[df['Description'].str.contains(search_query, case=False, na=False)]
    total = df['Amount'].sum() if not df.empty else 0
    categories = df.groupby('Category')['Amount'].sum().to_dict() if not df.empty else {}
    # Donut chart
    if not df.empty:
        cat_sum = df.groupby('Category')['Amount'].sum()
        donut_fig = go.Figure(data=[go.Pie(labels=cat_sum.index, values=cat_sum.values, hole=0.5)])
        donut_fig.update_layout(title_text='Spending by Category (Donut Chart)')
        donut_html = pio.to_html(donut_fig, full_html=False)
        # Bar chart
        bar_fig = px.bar(x=cat_sum.index, y=cat_sum.values, labels={'x':'Category','y':'Amount'}, title='Spending by Category (Bar Chart)')
        bar_html = pio.to_html(bar_fig, full_html=False)
        # Line chart
        daily = df.groupby('Date')['Amount'].sum().reset_index()
        line_fig = px.line(daily, x='Date', y='Amount', title='Spending Over Time (Line Chart)')
        line_html = pio.to_html(line_fig, full_html=False)
        # Progress bar (example for Food, budget 1000)
        spent = df[df['Category'] == 'Food']['Amount'].sum()
        budget = 1000
        progress_fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = spent,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': f"Progress for Food (Budget: {budget})"},
            gauge = {
                'axis': {'range': [None, budget]},
                'bar': {'color': "#3498db"},
                'steps' : [
                    {'range': [0, budget], 'color': "#e9ecef"}
                ],
            }
        ))
        progress_html = pio.to_html(progress_fig, full_html=False)
    else:
        donut_html = bar_html = line_html = progress_html = "<p>No data to display charts.</p>"
    return render_template('dashboard.html', total=total, categories=categories, expenses=df.to_dict('records'), donut_html=donut_html, bar_html=bar_html, line_html=line_html, progress_html=progress_html, years=years, selected_year=selected_year, selected_type=selected_type, search_query=search_query)

@app.route('/add', methods=['POST'])
def add_expense():
    date = request.form.get('date')
    category = request.form.get('category')
    custom_category = request.form.get('custom_category')
    amount = request.form.get('amount')
    description = request.form.get('description')
    year = request.form.get('year')
    record_type = request.form.get('type', 'Expense')
    if category == 'Other' and custom_category:
        category = custom_category
    if year:
        try:
            dt = pd.to_datetime(date)
            date = dt.replace(year=int(year)).strftime('%Y-%m-%d')
        except Exception:
            pass
    # For savings and spent from savings, force category to 'Saving'
    if record_type in ['Saving', 'SpentFromSaving']:
        category = 'Saving'
    # For spent from saving, amount should be negative
    if record_type == 'SpentFromSaving':
        try:
            amount = -abs(float(amount))
        except Exception:
            pass
    with open(DATA_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([date, category, amount, description, record_type])
    return redirect(url_for('dashboard'))

from calculator import calculate

@app.route('/calculate', methods=['POST'])
def calculator_route():
    expr = request.form.get('expression', '')
    result = calculate(expr)
    # Re-render dashboard with result
    # Repeat dashboard logic
    df = pd.read_csv(DATA_FILE)
    df['Date'] = pd.to_datetime(df['Date'])
    if 'Type' not in df.columns:
        df['Type'] = df.apply(lambda row: 'Expense', axis=1)
    years = sorted(df['Date'].dt.year.unique()) if not df.empty else []
    selected_year = request.args.get('filter_year', '')
    selected_type = request.args.get('filter_type', '')
    search_query = request.args.get('search', '')
    if selected_year:
        try:
            selected_year = int(selected_year)
            df = df[df['Date'].dt.year == selected_year]
        except Exception:
            selected_year = ''
    if selected_type:
        df = df[df['Type'] == selected_type]
    if search_query:
        df = df[df['Description'].str.contains(search_query, case=False, na=False)]
    total = df['Amount'].sum() if not df.empty else 0
    categories = df.groupby('Category')['Amount'].sum().to_dict() if not df.empty else {}
    if not df.empty:
        cat_sum = df.groupby('Category')['Amount'].sum()
        donut_fig = go.Figure(data=[go.Pie(labels=cat_sum.index, values=cat_sum.values, hole=0.5)])
        donut_fig.update_layout(title_text='Spending by Category (Donut Chart)')
        donut_html = pio.to_html(donut_fig, full_html=False)
        bar_fig = px.bar(x=cat_sum.index, y=cat_sum.values, labels={'x':'Category','y':'Amount'}, title='Spending by Category (Bar Chart)')
        bar_html = pio.to_html(bar_fig, full_html=False)
        daily = df.groupby('Date')['Amount'].sum().reset_index()
        line_fig = px.line(daily, x='Date', y='Amount', title='Spending Over Time (Line Chart)')
        line_html = pio.to_html(line_fig, full_html=False)
        spent = df[df['Category'] == 'Food']['Amount'].sum()
        budget = 1000
        progress_fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = spent,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': f"Progress for Food (Budget: {budget})"},
            gauge = {
                'axis': {'range': [None, budget]},
                'bar': {'color': "#3498db"},
                'steps' : [
                    {'range': [0, budget], 'color': "#e9ecef"}
                ],
            }
        ))
        progress_html = pio.to_html(progress_fig, full_html=False)
    else:
        donut_html = bar_html = line_html = progress_html = "<p>No data to display charts.</p>"
    return render_template('dashboard.html', total=total, categories=categories, expenses=df.to_dict('records'), donut_html=donut_html, bar_html=bar_html, line_html=line_html, progress_html=progress_html, years=years, selected_year=selected_year, selected_type=selected_type, search_query=search_query, calc_result=result)

if __name__ == '__main__':
    app.run(debug=True)
