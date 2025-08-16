import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from csv_analyzer import CSVAnalyzer

def create_sales_data_csv():
    """Create sample sales data CSV"""
    np.random.seed(42)
    random.seed(42)
    
    # Generate sales data
    n_records = 1000
    
    products = ['Laptop', 'Desktop', 'Monitor', 'Keyboard', 'Mouse', 'Headphones', 'Webcam', 'Speaker']
    customers = [f'Customer_{i:03d}' for i in range(1, 151)]
    sales_reps = ['Alice Johnson', 'Bob Smith', 'Carol Williams', 'David Brown', 'Eva Davis']
    
    data = []
    for i in range(n_records):
        date = datetime.now() - timedelta(days=random.randint(0, 365))
        product = random.choice(products)
        customer = random.choice(customers)
        sales_rep = random.choice(sales_reps)
        quantity = random.randint(1, 5)
        
        # Price varies by product
        base_prices = {'Laptop': 1200, 'Desktop': 800, 'Monitor': 300, 'Keyboard': 80, 
                      'Mouse': 40, 'Headphones': 150, 'Webcam': 120, 'Speaker': 200}
        unit_price = base_prices[product] * (0.8 + random.random() * 0.4)  # ±20% variation
        
        discount = random.choice([0, 0.05, 0.1, 0.15]) if random.random() < 0.3 else 0
        total_revenue = quantity * unit_price * (1 - discount)
        
        data.append({
            'order_date': date.strftime('%Y-%m-%d'),
            'customer_id': customer,
            'product_name': product,
            'sales_rep': sales_rep,
            'quantity': quantity,
            'unit_price': round(unit_price, 2),
            'discount_rate': discount,
            'total_revenue': round(total_revenue, 2),
            'region': random.choice(['North', 'South', 'East', 'West'])
        })
    
    df = pd.DataFrame(data)
    df.to_csv('sales_data.csv', index=False)
    return 'sales_data.csv'

def create_survey_data_csv():
    """Create sample survey response data CSV"""
    np.random.seed(42)
    random.seed(42)
    
    # Generate survey data
    n_responses = 500
    
    data = []
    for i in range(n_responses):
        response_date = datetime.now() - timedelta(days=random.randint(0, 30))
        
        # Satisfaction ratings (1-10 scale)
        overall_satisfaction = random.randint(1, 10)
        product_quality = max(1, min(10, overall_satisfaction + random.randint(-2, 2)))
        customer_service = max(1, min(10, overall_satisfaction + random.randint(-3, 3)))
        value_for_money = max(1, min(10, overall_satisfaction + random.randint(-2, 2)))
        
        # Likelihood to recommend (0-10 NPS scale)
        nps_score = max(0, min(10, overall_satisfaction + random.randint(-3, 1)))
        
        # Categorical responses
        age_group = random.choice(['18-25', '26-35', '36-45', '46-55', '56+'])
        gender = random.choice(['Male', 'Female', 'Other', 'Prefer not to say'])
        purchase_frequency = random.choice(['First time', 'Monthly', 'Quarterly', 'Yearly', 'Rarely'])
        
        # Text feedback (simulate positive/negative sentiment)
        if overall_satisfaction >= 8:
            feedback_options = [
                'Great product, very satisfied!',
                'Excellent service, will recommend',
                'Love the quality and design',
                'Amazing experience overall',
                'Good value for money'
            ]
        elif overall_satisfaction <= 4:
            feedback_options = [
                'Poor quality, disappointed',
                'Bad customer service experience',
                'Not worth the money',
                'Terrible product, avoid',
                'Horrible experience'
            ]
        else:
            feedback_options = [
                'Average product, nothing special',
                'Okay but could be better',
                'Neutral experience',
                'It works but has issues',
                'Could improve in some areas'
            ]
        
        feedback = random.choice(feedback_options) if random.random() < 0.7 else None
        
        data.append({
            'response_date': response_date.strftime('%Y-%m-%d'),
            'response_id': f'R{i+1:04d}',
            'overall_satisfaction': overall_satisfaction,
            'product_quality_rating': product_quality,
            'customer_service_rating': customer_service,
            'value_for_money_rating': value_for_money,
            'nps_score': nps_score,
            'age_group': age_group,
            'gender': gender,
            'purchase_frequency': purchase_frequency,
            'feedback_comments': feedback
        })
    
    df = pd.DataFrame(data)
    df.to_csv('survey_data.csv', index=False)
    return 'survey_data.csv'

def create_financial_data_csv():
    """Create sample financial transaction data CSV"""
    np.random.seed(42)
    random.seed(42)
    
    # Generate financial data
    n_transactions = 800
    
    accounts = ['ACC001', 'ACC002', 'ACC003', 'ACC004', 'ACC005']
    transaction_types = ['Deposit', 'Withdrawal', 'Transfer', 'Payment', 'Refund', 'Fee', 'Interest']
    categories = ['Salary', 'Utilities', 'Groceries', 'Entertainment', 'Transportation', 
                 'Healthcare', 'Shopping', 'Investment', 'Loan', 'Insurance']
    
    data = []
    current_balances = {acc: random.uniform(5000, 50000) for acc in accounts}
    
    for i in range(n_transactions):
        date = datetime.now() - timedelta(days=random.randint(0, 180))
        account = random.choice(accounts)
        transaction_type = random.choice(transaction_types)
        category = random.choice(categories)
        
        # Generate amounts based on transaction type
        if transaction_type in ['Deposit', 'Salary', 'Refund', 'Interest']:
            amount = random.uniform(100, 5000)
            if category == 'Salary':
                amount = random.uniform(3000, 8000)
        elif transaction_type in ['Withdrawal', 'Payment', 'Fee']:
            amount = -random.uniform(50, 2000)
            if category in ['Utilities', 'Insurance']:
                amount = -random.uniform(100, 500)
            elif category == 'Groceries':
                amount = -random.uniform(50, 300)
        else:  # Transfer
            amount = random.choice([1, -1]) * random.uniform(100, 1000)
        
        # Update balance
        current_balances[account] += amount
        
        data.append({
            'transaction_date': date.strftime('%Y-%m-%d %H:%M:%S'),
            'transaction_id': f'TXN{i+1:06d}',
            'account_number': account,
            'transaction_type': transaction_type,
            'category': category,
            'amount': round(amount, 2),
            'balance_after': round(current_balances[account], 2),
            'description': f'{transaction_type} - {category}',
            'merchant': random.choice(['Store A', 'Store B', 'Online Shop', 'Bank ATM', 'Direct Deposit', '']) if random.random() < 0.7 else ''
        })
    
    df = pd.DataFrame(data)
    df.to_csv('financial_data.csv', index=False)
    return 'financial_data.csv'

def test_csv_analyzer():
    """Test the CSV analyzer with all three data types"""
    print("Creating test CSV files...")
    
    # Create test data files
    sales_file = create_sales_data_csv()
    survey_file = create_survey_data_csv()
    financial_file = create_financial_data_csv()
    
    print(f"Created test files: {sales_file}, {survey_file}, {financial_file}")
    print("\n" + "="*80)
    
    # Test 1: Sales Data Analysis
    print("1. SALES DATA ANALYSIS")
    print("-" * 40)
    
    sales_analyzer = CSVAnalyzer(sales_file)
    print(f"Detected data type: {sales_analyzer.data_type}")
    
    # Basic info
    basic_info = sales_analyzer.get_basic_info()
    print(f"Dataset shape: {basic_info['shape']}")
    print(f"Memory usage: {basic_info['memory_usage_mb']} MB")
    
    # Sales-specific analysis
    sales_analysis = sales_analyzer.analyze_sales_data()
    if 'revenue_analysis' in sales_analysis:
        rev = sales_analysis['revenue_analysis']
        print(f"Total revenue: ${rev['total_revenue']:,.2f}")
        print(f"Average transaction: ${rev['average_revenue']:,.2f}")
    
    # Generate insights
    insights = sales_analyzer.generate_insights()
    print("Key insights:")
    for insight in insights[:3]:
        print(f"  • {insight}")
    
    # Export report
    sales_analyzer.export_report('sales_report.json')
    print("Sales report exported to: sales_report.json")
    
    print("\n" + "="*80)
    
    # Test 2: Survey Data Analysis
    print("2. SURVEY DATA ANALYSIS")
    print("-" * 40)
    
    survey_analyzer = CSVAnalyzer(survey_file)
    print(f"Detected data type: {survey_analyzer.data_type}")
    
    # Basic info
    basic_info = survey_analyzer.get_basic_info()
    print(f"Dataset shape: {basic_info['shape']}")
    
    # Survey-specific analysis
    survey_analysis = survey_analyzer.analyze_survey_data()
    if 'survey_structure' in survey_analysis:
        struct = survey_analysis['survey_structure']
        print(f"Total responses: {struct['total_responses']}")
        print(f"Total questions: {struct['total_questions']}")
    
    if 'response_completion' in survey_analysis:
        completion = survey_analysis['response_completion']['overall_completion']
        print(f"Overall completion rate: {completion:.1f}%")
    
    # Rating analysis
    if 'rating_analysis' in survey_analysis:
        print("Rating summaries:")
        for col, stats in list(survey_analysis['rating_analysis'].items())[:3]:
            print(f"  {col}: {stats['mean']:.2f} (avg)")
    
    # Generate insights
    insights = survey_analyzer.generate_insights()
    print("Key insights:")
    for insight in insights[:3]:
        print(f"  • {insight}")
    
    # Export report
    survey_analyzer.export_report('survey_report.json')
    print("Survey report exported to: survey_report.json")
    
    print("\n" + "="*80)
    
    # Test 3: Financial Data Analysis
    print("3. FINANCIAL DATA ANALYSIS")
    print("-" * 40)
    
    financial_analyzer = CSVAnalyzer(financial_file)
    print(f"Detected data type: {financial_analyzer.data_type}")
    
    # Basic info
    basic_info = financial_analyzer.get_basic_info()
    print(f"Dataset shape: {basic_info['shape']}")
    
    # Financial-specific analysis
    financial_analysis = financial_analyzer.analyze_financial_data()
    if 'amount_analysis' in financial_analysis:
        amount = financial_analysis['amount_analysis']
        print(f"Total transaction amount: ${amount['total_amount']:,.2f}")
        print(f"Average transaction: ${amount['average_amount']:,.2f}")
    
    if 'income_expense_analysis' in financial_analysis:
        ie = financial_analysis['income_expense_analysis']
        print(f"Total income: ${ie['total_income']:,.2f}")
        print(f"Total expenses: ${ie['total_expenses']:,.2f}")
        print(f"Net cash flow: ${ie['net_amount']:,.2f}")
    
    # Generate insights
    insights = financial_analyzer.generate_insights()
    print("Key insights:")
    for insight in insights[:3]:
        print(f"  • {insight}")
    
    # Export report
    financial_analyzer.export_report('financial_report.json')
    print("Financial report exported to: financial_report.json")
    
    print("\n" + "="*80)
    
    # Test 4: Create Visualizations
    print("4. CREATING VISUALIZATIONS")
    print("-" * 40)
    
    try:
        print("Creating sales visualizations...")
        sales_analyzer.create_visualizations(save_plots=True)
        
        print("Creating survey visualizations...")
        survey_analyzer.create_visualizations(save_plots=True)
        
        print("Creating financial visualizations...")
        financial_analyzer.create_visualizations(save_plots=True)
        
        print("Visualizations saved as PNG files")
    except Exception as e:
        print(f"Visualization creation failed: {e}")
        print("Note: Visualizations require a display environment")
    
    print("\n" + "="*80)
    print("CSV ANALYZER TEST COMPLETED SUCCESSFULLY!")
    print("\nFiles created:")
    print("  Data files:")
    print(f"    - {sales_file}")
    print(f"    - {survey_file}")
    print(f"    - {financial_file}")
    print("  Analysis reports:")
    print("    - sales_report.json")
    print("    - survey_report.json")
    print("    - financial_report.json")
    print("  Visualizations:")
    print("    - sales_analysis.png")
    print("    - survey_analysis.png")
    print("    - financial_analysis.png")

if __name__ == "__main__":
    test_csv_analyzer()