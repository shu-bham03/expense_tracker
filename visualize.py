import plotly.graph_objects as go
import plotly.express as px
def plotly_donut_chart():
	df = load_data()
	cat_sum = df.groupby('Category')['Amount'].sum()
	fig = go.Figure(data=[go.Pie(labels=cat_sum.index, values=cat_sum.values, hole=0.5)])
	fig.update_layout(title_text='Spending by Category (Donut Chart)')
	fig.show()

def plotly_bar_chart():
	df = load_data()
	cat_sum = df.groupby('Category')['Amount'].sum().sort_values(ascending=False)
	fig = px.bar(x=cat_sum.index, y=cat_sum.values, labels={'x':'Category','y':'Amount'}, title='Spending by Category (Bar Chart)')
	fig.show()

def plotly_line_chart():
	df = load_data()
	df['Date'] = pd.to_datetime(df['Date'])
	daily = df.groupby('Date')['Amount'].sum().reset_index()
	fig = px.line(daily, x='Date', y='Amount', title='Spending Over Time (Line Chart)')
	fig.show()

def plotly_progress_bar(category='Food', budget=1000):
	df = load_data()
	spent = df[df['Category'] == category]['Amount'].sum()
	percent = min(spent / budget, 1.0)
	fig = go.Figure(go.Indicator(
		mode = "gauge+number",
		value = spent,
		domain = {'x': [0, 1], 'y': [0, 1]},
		title = {'text': f"Progress for {category} (Budget: {budget})"},
		gauge = {
			'axis': {'range': [None, budget]},
			'bar': {'color': "#3498db"},
			'steps' : [
				{'range': [0, budget], 'color': "#e9ecef"}
			],
		}
	))
	fig.show()

"""
Visualization logic for Smart Expense Tracker
Phase 3: Data Analysis & Visualization
"""
import os
import csv
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'expenses.csv')

def load_data():
	return pd.read_csv(DATA_FILE)

def plot_spending_by_category():
	df = load_data()
	cat_sum = df.groupby('Category')['Amount'].sum().sort_values(ascending=False)
	plt.figure(figsize=(8,5))
	sns.barplot(x=cat_sum.index, y=cat_sum.values)
	plt.title('Spending by Category')
	plt.ylabel('Amount')
	plt.xlabel('Category')
	plt.tight_layout()
	plt.show()

def plot_spending_over_time():
	df = load_data()
	df['Date'] = pd.to_datetime(df['Date'])
	daily = df.groupby('Date')['Amount'].sum()
	plt.figure(figsize=(10,5))
	plt.plot(daily.index, daily.values, marker='o')
	plt.title('Spending Over Time')
	plt.ylabel('Amount')
	plt.xlabel('Date')
	plt.tight_layout()
	plt.show()

def plot_category_share():
	df = load_data()
	cat_sum = df.groupby('Category')['Amount'].sum()
	plt.figure(figsize=(6,6))
	plt.pie(cat_sum, labels=cat_sum.index, autopct='%1.1f%%', startangle=140)
	plt.title('Category Share')
	plt.tight_layout()
	plt.show()

def export_monthly_report():
	df = load_data()
	df['Date'] = pd.to_datetime(df['Date'])
	df['Month'] = df['Date'].dt.to_period('M')
	report_rows = []
	for month, group in df.groupby('Month'):
		total = group['Amount'].sum()
		average = group['Amount'].mean()
		highest = group['Amount'].max()
		top_categories = group.groupby('Category')['Amount'].sum().sort_values(ascending=False).head(3)
		top_cat_str = '; '.join([f"{cat}: {amt}" for cat, amt in top_categories.items()])
		report_rows.append([str(month), total, average, highest, top_cat_str])
	report_file = os.path.join(os.path.dirname(__file__), 'reports', 'monthly_report.csv')
	with open(report_file, 'w', newline='', encoding='utf-8') as f:
		writer = csv.writer(f)
		writer.writerow(['Month', 'Total', 'Average', 'Highest', 'Top 3 Categories'])
		writer.writerows(report_rows)
	print(f"Monthly report exported to {report_file}")
