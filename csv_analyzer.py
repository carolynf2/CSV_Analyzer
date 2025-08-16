import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class CSVAnalyzer:
    def __init__(self, csv_path: Optional[str] = None):
        self.csv_path = csv_path
        self.df = None
        self.data_type = None
        
        if csv_path:
            self.load_csv(csv_path)
    
    def load_csv(self, csv_path: str, **kwargs) -> None:
        """Load CSV file with automatic data type detection"""
        try:
            self.df = pd.read_csv(csv_path, **kwargs)
            self.csv_path = csv_path
            self.data_type = self._detect_data_type()
            
            # Automatic date parsing
            self._parse_dates()
            
        except Exception as e:
            raise ValueError(f"Error loading CSV file: {str(e)}")
    
    def _detect_data_type(self) -> str:
        """Automatically detect if this is sales, survey, or financial data"""
        if self.df is None:
            return "unknown"
        
        columns_lower = [col.lower() for col in self.df.columns]
        
        # Sales data indicators
        sales_keywords = ['sale', 'revenue', 'product', 'quantity', 'price', 'customer', 'order', 'discount']
        sales_score = sum(1 for keyword in sales_keywords if any(keyword in col for col in columns_lower))
        
        # Survey data indicators
        survey_keywords = ['response', 'rating', 'satisfaction', 'survey', 'feedback', 'score', 'question']
        survey_score = sum(1 for keyword in survey_keywords if any(keyword in col for col in columns_lower))
        
        # Financial data indicators
        financial_keywords = ['amount', 'balance', 'transaction', 'account', 'debit', 'credit', 'expense', 'income']
        financial_score = sum(1 for keyword in financial_keywords if any(keyword in col for col in columns_lower))
        
        if sales_score >= survey_score and sales_score >= financial_score:
            return "sales"
        elif survey_score >= financial_score:
            return "survey"
        else:
            return "financial"
    
    def _parse_dates(self) -> None:
        """Automatically parse date columns"""
        if self.df is None:
            return
        
        date_keywords = ['date', 'time', 'created', 'updated', 'timestamp']
        
        for col in self.df.columns:
            if any(keyword in col.lower() for keyword in date_keywords):
                try:
                    self.df[col] = pd.to_datetime(self.df[col], errors='ignore')
                except:
                    pass
    
    def get_basic_info(self) -> Dict[str, Any]:
        """Get basic information about the dataset"""
        if self.df is None:
            raise ValueError("No data loaded")
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        text_cols = self.df.select_dtypes(include=['object']).columns.tolist()
        date_cols = self.df.select_dtypes(include=['datetime64']).columns.tolist()
        
        return {
            'file_path': self.csv_path,
            'detected_type': self.data_type,
            'shape': self.df.shape,
            'columns': list(self.df.columns),
            'numeric_columns': numeric_cols,
            'text_columns': text_cols,
            'date_columns': date_cols,
            'memory_usage_mb': round(self.df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
            'missing_values': self.df.isnull().sum().to_dict(),
            'data_types': self.df.dtypes.to_dict()
        }
    
    def analyze_sales_data(self) -> Dict[str, Any]:
        """Specialized analysis for sales data"""
        if self.df is None:
            raise ValueError("No data loaded")
        
        analysis = {}
        
        # Find key columns
        revenue_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                       for keyword in ['revenue', 'sales', 'amount', 'total', 'price']) and 
                       pd.api.types.is_numeric_dtype(self.df[col])]
        quantity_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                        for keyword in ['quantity', 'qty', 'units', 'count']) and 
                        pd.api.types.is_numeric_dtype(self.df[col])]
        product_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                       for keyword in ['product', 'item', 'sku', 'category'])]
        customer_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                        for keyword in ['customer', 'client', 'buyer'])]
        date_cols = self.df.select_dtypes(include=['datetime64']).columns.tolist()
        
        analysis['key_columns'] = {
            'revenue': revenue_cols,
            'quantity': quantity_cols,
            'product': product_cols,
            'customer': customer_cols,
            'date': date_cols
        }
        
        # Revenue analysis
        if revenue_cols:
            main_revenue_col = revenue_cols[0]
            analysis['revenue_analysis'] = {
                'total_revenue': float(self.df[main_revenue_col].sum()),
                'average_revenue': float(self.df[main_revenue_col].mean()),
                'median_revenue': float(self.df[main_revenue_col].median()),
                'min_revenue': float(self.df[main_revenue_col].min()),
                'max_revenue': float(self.df[main_revenue_col].max()),
                'std_revenue': float(self.df[main_revenue_col].std())
            }
        
        # Product analysis
        if product_cols:
            main_product_col = product_cols[0]
            product_stats = self.df[main_product_col].value_counts()
            analysis['product_analysis'] = {
                'total_products': len(product_stats),
                'top_products': product_stats.head(10).to_dict(),
                'product_distribution': product_stats.describe().to_dict()
            }
            
            # Revenue by product
            if revenue_cols:
                revenue_by_product = self.df.groupby(main_product_col)[revenue_cols[0]].agg(['sum', 'mean', 'count'])
                analysis['revenue_by_product'] = revenue_by_product.sort_values('sum', ascending=False).head(10).to_dict()
        
        # Customer analysis
        if customer_cols:
            main_customer_col = customer_cols[0]
            customer_stats = self.df[main_customer_col].value_counts()
            analysis['customer_analysis'] = {
                'total_customers': len(customer_stats),
                'repeat_customers': len(customer_stats[customer_stats > 1]),
                'average_orders_per_customer': float(customer_stats.mean()),
                'top_customers': customer_stats.head(10).to_dict()
            }
            
            # Revenue by customer
            if revenue_cols:
                revenue_by_customer = self.df.groupby(main_customer_col)[revenue_cols[0]].agg(['sum', 'mean', 'count'])
                analysis['revenue_by_customer'] = revenue_by_customer.sort_values('sum', ascending=False).head(10).to_dict()
        
        # Time-based analysis
        if date_cols and revenue_cols:
            main_date_col = date_cols[0]
            main_revenue_col = revenue_cols[0]
            
            # Daily revenue
            daily_revenue = self.df.groupby(self.df[main_date_col].dt.date)[main_revenue_col].sum()
            
            # Monthly revenue
            monthly_revenue = self.df.groupby(self.df[main_date_col].dt.to_period('M'))[main_revenue_col].sum()
            
            analysis['time_analysis'] = {
                'date_range': {
                    'start': str(self.df[main_date_col].min()),
                    'end': str(self.df[main_date_col].max())
                },
                'daily_revenue_stats': daily_revenue.describe().to_dict(),
                'monthly_revenue': {str(k): float(v) for k, v in monthly_revenue.to_dict().items()},
                'best_day': {
                    'date': str(daily_revenue.idxmax()),
                    'revenue': float(daily_revenue.max())
                },
                'worst_day': {
                    'date': str(daily_revenue.idxmin()),
                    'revenue': float(daily_revenue.min())
                }
            }
        
        return analysis
    
    def analyze_survey_data(self) -> Dict[str, Any]:
        """Specialized analysis for survey response data"""
        if self.df is None:
            raise ValueError("No data loaded")
        
        analysis = {}
        
        # Find rating/score columns
        rating_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                      for keyword in ['rating', 'score', 'satisfaction', 'scale'])]
        
        # Find categorical response columns
        categorical_cols = self.df.select_dtypes(include=['object']).columns.tolist()
        
        # Find numeric response columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        
        analysis['survey_structure'] = {
            'total_responses': len(self.df),
            'total_questions': len(self.df.columns),
            'rating_columns': rating_cols,
            'categorical_columns': categorical_cols,
            'numeric_columns': numeric_cols
        }
        
        # Response completion analysis
        completion_rate = (1 - self.df.isnull().sum() / len(self.df)) * 100
        analysis['response_completion'] = {
            'completion_rates': completion_rate.to_dict(),
            'overall_completion': float(completion_rate.mean()),
            'questions_with_low_response': completion_rate[completion_rate < 80].to_dict()
        }
        
        # Rating analysis
        if rating_cols:
            rating_analysis = {}
            for col in rating_cols:
                if pd.api.types.is_numeric_dtype(self.df[col]):
                    rating_analysis[col] = {
                        'mean': float(self.df[col].mean()),
                        'median': float(self.df[col].median()),
                        'std': float(self.df[col].std()),
                        'min': float(self.df[col].min()),
                        'max': float(self.df[col].max()),
                        'distribution': self.df[col].value_counts().sort_index().to_dict()
                    }
            analysis['rating_analysis'] = rating_analysis
        
        # Categorical response analysis
        categorical_analysis = {}
        for col in categorical_cols:
            if col not in rating_cols:  # Avoid double-counting
                value_counts = self.df[col].value_counts()
                categorical_analysis[col] = {
                    'unique_responses': len(value_counts),
                    'most_common': value_counts.head(5).to_dict(),
                    'response_distribution': (value_counts / len(self.df) * 100).to_dict()
                }
        analysis['categorical_analysis'] = categorical_analysis
        
        # Sentiment analysis (simple keyword-based)
        text_cols = [col for col in categorical_cols if self.df[col].dtype == 'object']
        if text_cols:
            sentiment_analysis = {}
            positive_keywords = ['good', 'great', 'excellent', 'satisfied', 'happy', 'love', 'amazing']
            negative_keywords = ['bad', 'poor', 'terrible', 'unsatisfied', 'hate', 'awful', 'horrible']
            
            for col in text_cols:
                text_data = self.df[col].dropna().astype(str).str.lower()
                positive_count = sum(text_data.str.contains('|'.join(positive_keywords), na=False))
                negative_count = sum(text_data.str.contains('|'.join(negative_keywords), na=False))
                total_responses = len(text_data)
                
                sentiment_analysis[col] = {
                    'positive_responses': positive_count,
                    'negative_responses': negative_count,
                    'neutral_responses': total_responses - positive_count - negative_count,
                    'sentiment_score': (positive_count - negative_count) / total_responses if total_responses > 0 else 0
                }
            
            analysis['sentiment_analysis'] = sentiment_analysis
        
        return analysis
    
    def analyze_financial_data(self) -> Dict[str, Any]:
        """Specialized analysis for financial records"""
        if self.df is None:
            raise ValueError("No data loaded")
        
        analysis = {}
        
        # Find financial columns
        amount_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                      for keyword in ['amount', 'balance', 'value', 'total']) and 
                      pd.api.types.is_numeric_dtype(self.df[col])]
        transaction_type_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                               for keyword in ['type', 'category', 'description'])]
        account_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                       for keyword in ['account', 'id', 'number'])]
        date_cols = self.df.select_dtypes(include=['datetime64']).columns.tolist()
        
        analysis['financial_structure'] = {
            'total_records': len(self.df),
            'amount_columns': amount_cols,
            'transaction_type_columns': transaction_type_cols,
            'account_columns': account_cols,
            'date_columns': date_cols
        }
        
        # Amount analysis
        if amount_cols:
            main_amount_col = amount_cols[0]
            amounts = self.df[main_amount_col]
            
            analysis['amount_analysis'] = {
                'total_amount': float(amounts.sum()),
                'average_amount': float(amounts.mean()),
                'median_amount': float(amounts.median()),
                'std_amount': float(amounts.std()),
                'min_amount': float(amounts.min()),
                'max_amount': float(amounts.max()),
                'positive_transactions': len(amounts[amounts > 0]),
                'negative_transactions': len(amounts[amounts < 0]),
                'zero_transactions': len(amounts[amounts == 0])
            }
            
            # Detect income vs expenses
            positive_amount = amounts[amounts > 0].sum()
            negative_amount = abs(amounts[amounts < 0].sum())
            
            analysis['income_expense_analysis'] = {
                'total_income': float(positive_amount),
                'total_expenses': float(negative_amount),
                'net_amount': float(positive_amount - negative_amount),
                'expense_ratio': float(negative_amount / positive_amount) if positive_amount > 0 else 0
            }
        
        # Transaction type analysis
        if transaction_type_cols:
            main_type_col = transaction_type_cols[0]
            type_counts = self.df[main_type_col].value_counts()
            
            analysis['transaction_type_analysis'] = {
                'transaction_types': type_counts.to_dict(),
                'most_common_type': type_counts.index[0] if len(type_counts) > 0 else None,
                'type_distribution': (type_counts / len(self.df) * 100).to_dict()
            }
            
            # Amount by transaction type
            if amount_cols:
                amount_by_type = self.df.groupby(main_type_col)[amount_cols[0]].agg(['sum', 'mean', 'count'])
                analysis['amount_by_transaction_type'] = amount_by_type.to_dict()
        
        # Account analysis
        if account_cols:
            main_account_col = account_cols[0]
            account_counts = self.df[main_account_col].value_counts()
            
            analysis['account_analysis'] = {
                'total_accounts': len(account_counts),
                'transactions_per_account': account_counts.to_dict(),
                'most_active_account': account_counts.index[0] if len(account_counts) > 0 else None
            }
            
            # Balance by account
            if amount_cols:
                balance_by_account = self.df.groupby(main_account_col)[amount_cols[0]].sum()
                analysis['balance_by_account'] = balance_by_account.to_dict()
        
        # Time-based financial analysis
        if date_cols and amount_cols:
            main_date_col = date_cols[0]
            main_amount_col = amount_cols[0]
            
            # Monthly cash flow
            monthly_flow = self.df.groupby(self.df[main_date_col].dt.to_period('M'))[main_amount_col].sum()
            
            # Daily balances
            daily_flow = self.df.groupby(self.df[main_date_col].dt.date)[main_amount_col].sum()
            
            analysis['time_based_analysis'] = {
                'date_range': {
                    'start': str(self.df[main_date_col].min()),
                    'end': str(self.df[main_date_col].max())
                },
                'monthly_cash_flow': {str(k): float(v) for k, v in monthly_flow.to_dict().items()},
                'daily_flow_stats': daily_flow.describe().to_dict(),
                'best_day': {
                    'date': str(daily_flow.idxmax()),
                    'amount': float(daily_flow.max())
                },
                'worst_day': {
                    'date': str(daily_flow.idxmin()),
                    'amount': float(daily_flow.min())
                }
            }
        
        # Financial health indicators
        if amount_cols:
            amounts = self.df[amount_cols[0]]
            analysis['financial_health'] = {
                'volatility': float(amounts.std()),
                'transaction_frequency': len(self.df),
                'average_transaction_size': float(abs(amounts).mean()),
                'large_transactions': len(amounts[abs(amounts) > amounts.std() * 2])
            }
        
        return analysis
    
    def generate_insights(self) -> List[str]:
        """Generate key insights based on data type"""
        if self.df is None:
            raise ValueError("No data loaded")
        
        insights = []
        
        if self.data_type == "sales":
            analysis = self.analyze_sales_data()
            
            if 'revenue_analysis' in analysis:
                rev = analysis['revenue_analysis']
                insights.append(f"Total revenue: ${rev['total_revenue']:,.2f} with average transaction of ${rev['average_revenue']:,.2f}")
            
            if 'product_analysis' in analysis:
                prod = analysis['product_analysis']
                insights.append(f"Analyzed {prod['total_products']} different products")
                if 'top_products' in prod:
                    top_product = list(prod['top_products'].keys())[0]
                    insights.append(f"Best-selling product: {top_product}")
            
            if 'customer_analysis' in analysis:
                cust = analysis['customer_analysis']
                repeat_rate = (cust['repeat_customers'] / cust['total_customers']) * 100
                insights.append(f"Customer retention: {repeat_rate:.1f}% of customers made repeat purchases")
        
        elif self.data_type == "survey":
            analysis = self.analyze_survey_data()
            
            completion = analysis['response_completion']['overall_completion']
            insights.append(f"Survey completion rate: {completion:.1f}%")
            
            if 'rating_analysis' in analysis:
                for col, stats in analysis['rating_analysis'].items():
                    insights.append(f"Average {col}: {stats['mean']:.2f} (scale {stats['min']}-{stats['max']})")
            
            if 'sentiment_analysis' in analysis:
                for col, sentiment in analysis['sentiment_analysis'].items():
                    if sentiment['sentiment_score'] > 0.1:
                        insights.append(f"Positive sentiment detected in {col}")
                    elif sentiment['sentiment_score'] < -0.1:
                        insights.append(f"Negative sentiment detected in {col}")
        
        elif self.data_type == "financial":
            analysis = self.analyze_financial_data()
            
            if 'income_expense_analysis' in analysis:
                ie = analysis['income_expense_analysis']
                insights.append(f"Net cash flow: ${ie['net_amount']:,.2f} (Income: ${ie['total_income']:,.2f}, Expenses: ${ie['total_expenses']:,.2f})")
                
                if ie['net_amount'] > 0:
                    insights.append("Positive cash flow - income exceeds expenses")
                else:
                    insights.append("Negative cash flow - expenses exceed income")
            
            if 'financial_health' in analysis:
                health = analysis['financial_health']
                insights.append(f"Transaction volatility: ${health['volatility']:,.2f}")
                insights.append(f"Detected {health['large_transactions']} unusually large transactions")
        
        return insights
    
    def create_summary_report(self) -> Dict[str, Any]:
        """Create a comprehensive summary report"""
        if self.df is None:
            raise ValueError("No data loaded")
        
        report = {
            'basic_info': self.get_basic_info(),
            'insights': self.generate_insights(),
            'generated_at': datetime.now().isoformat()
        }
        
        if self.data_type == "sales":
            report['specialized_analysis'] = self.analyze_sales_data()
        elif self.data_type == "survey":
            report['specialized_analysis'] = self.analyze_survey_data()
        elif self.data_type == "financial":
            report['specialized_analysis'] = self.analyze_financial_data()
        
        return report
    
    def export_report(self, output_file: str, format: str = 'json') -> None:
        """Export analysis report to file"""
        import json
        
        report = self.create_summary_report()
        
        if format.lower() == 'json':
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2, default=str)
        else:
            raise ValueError("Only JSON format is currently supported")
    
    def create_visualizations(self, save_plots: bool = True) -> None:
        """Create relevant visualizations based on data type"""
        if self.df is None:
            raise ValueError("No data loaded")
        
        plt.style.use('default')
        
        if self.data_type == "sales":
            self._create_sales_plots(save_plots)
        elif self.data_type == "survey":
            self._create_survey_plots(save_plots)
        elif self.data_type == "financial":
            self._create_financial_plots(save_plots)
    
    def _create_sales_plots(self, save_plots: bool) -> None:
        """Create sales-specific visualizations"""
        revenue_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                       for keyword in ['revenue', 'sales', 'amount', 'total', 'price'])]
        product_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                       for keyword in ['product', 'item', 'category'])]
        date_cols = self.df.select_dtypes(include=['datetime64']).columns.tolist()
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Sales Data Analysis', fontsize=16)
        
        # Revenue distribution
        if revenue_cols:
            axes[0, 0].hist(self.df[revenue_cols[0]].dropna(), bins=30, alpha=0.7)
            axes[0, 0].set_title('Revenue Distribution')
            axes[0, 0].set_xlabel('Revenue')
            axes[0, 0].set_ylabel('Frequency')
        
        # Top products
        if product_cols:
            top_products = self.df[product_cols[0]].value_counts().head(10)
            axes[0, 1].bar(range(len(top_products)), top_products.values)
            axes[0, 1].set_title('Top 10 Products by Sales Count')
            axes[0, 1].set_ylabel('Sales Count')
            axes[0, 1].set_xticks(range(len(top_products)))
            axes[0, 1].set_xticklabels(top_products.index, rotation=45, ha='right')
        
        # Revenue over time
        if date_cols and revenue_cols:
            daily_revenue = self.df.groupby(self.df[date_cols[0]].dt.date)[revenue_cols[0]].sum()
            axes[1, 0].plot(daily_revenue.index, daily_revenue.values)
            axes[1, 0].set_title('Revenue Over Time')
            axes[1, 0].set_xlabel('Date')
            axes[1, 0].set_ylabel('Revenue')
            axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Revenue by product
        if product_cols and revenue_cols:
            revenue_by_product = self.df.groupby(product_cols[0])[revenue_cols[0]].sum().head(10)
            axes[1, 1].barh(range(len(revenue_by_product)), revenue_by_product.values)
            axes[1, 1].set_title('Revenue by Product (Top 10)')
            axes[1, 1].set_xlabel('Revenue')
            axes[1, 1].set_yticks(range(len(revenue_by_product)))
            axes[1, 1].set_yticklabels(revenue_by_product.index)
        
        plt.tight_layout()
        if save_plots:
            plt.savefig('sales_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _create_survey_plots(self, save_plots: bool) -> None:
        """Create survey-specific visualizations"""
        rating_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                      for keyword in ['rating', 'score', 'satisfaction'])]
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Survey Response Analysis', fontsize=16)
        
        # Response completion rates
        completion_rates = (1 - self.df.isnull().sum() / len(self.df)) * 100
        axes[0, 0].bar(range(len(completion_rates)), completion_rates.values)
        axes[0, 0].set_title('Response Completion Rates by Question')
        axes[0, 0].set_ylabel('Completion Rate (%)')
        axes[0, 0].set_xlabel('Questions')
        
        # Rating distributions
        if rating_cols:
            for i, col in enumerate(rating_cols[:2]):  # Show first 2 rating columns
                if pd.api.types.is_numeric_dtype(self.df[col]):
                    axes[0, 1].hist(self.df[col].dropna(), alpha=0.7, label=col, bins=10)
            axes[0, 1].set_title('Rating Distributions')
            axes[0, 1].set_xlabel('Rating')
            axes[0, 1].set_ylabel('Frequency')
            axes[0, 1].legend()
        
        # Average ratings
        if rating_cols:
            avg_ratings = {}
            for col in rating_cols:
                if pd.api.types.is_numeric_dtype(self.df[col]):
                    avg_ratings[col] = self.df[col].mean()
            
            if avg_ratings:
                axes[1, 0].bar(range(len(avg_ratings)), list(avg_ratings.values()))
                axes[1, 0].set_title('Average Ratings by Question')
                axes[1, 0].set_ylabel('Average Rating')
                axes[1, 0].set_xticks(range(len(avg_ratings)))
                axes[1, 0].set_xticklabels(list(avg_ratings.keys()), rotation=45, ha='right')
        
        # Missing data heatmap
        missing_data = self.df.isnull().sum()
        axes[1, 1].bar(range(len(missing_data)), missing_data.values)
        axes[1, 1].set_title('Missing Responses by Question')
        axes[1, 1].set_ylabel('Missing Count')
        axes[1, 1].set_xlabel('Questions')
        
        plt.tight_layout()
        if save_plots:
            plt.savefig('survey_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _create_financial_plots(self, save_plots: bool) -> None:
        """Create financial-specific visualizations"""
        amount_cols = [col for col in self.df.columns if any(keyword in col.lower() 
                      for keyword in ['amount', 'balance', 'value'])]
        date_cols = self.df.select_dtypes(include=['datetime64']).columns.tolist()
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Financial Data Analysis', fontsize=16)
        
        if amount_cols:
            main_amount_col = amount_cols[0]
            
            # Amount distribution
            axes[0, 0].hist(self.df[main_amount_col].dropna(), bins=30, alpha=0.7)
            axes[0, 0].set_title('Transaction Amount Distribution')
            axes[0, 0].set_xlabel('Amount')
            axes[0, 0].set_ylabel('Frequency')
            
            # Income vs Expenses
            positive_amounts = self.df[self.df[main_amount_col] > 0][main_amount_col]
            negative_amounts = self.df[self.df[main_amount_col] < 0][main_amount_col]
            
            axes[0, 1].hist([positive_amounts, abs(negative_amounts)], 
                           bins=20, alpha=0.7, label=['Income', 'Expenses'])
            axes[0, 1].set_title('Income vs Expenses Distribution')
            axes[0, 1].set_xlabel('Amount')
            axes[0, 1].set_ylabel('Frequency')
            axes[0, 1].legend()
            
            # Cash flow over time
            if date_cols:
                daily_flow = self.df.groupby(self.df[date_cols[0]].dt.date)[main_amount_col].sum()
                cumulative_flow = daily_flow.cumsum()
                
                axes[1, 0].plot(daily_flow.index, daily_flow.values, alpha=0.7, label='Daily Flow')
                axes[1, 0].plot(cumulative_flow.index, cumulative_flow.values, label='Cumulative Flow')
                axes[1, 0].set_title('Cash Flow Over Time')
                axes[1, 0].set_xlabel('Date')
                axes[1, 0].set_ylabel('Amount')
                axes[1, 0].legend()
                axes[1, 0].tick_params(axis='x', rotation=45)
            
            # Transaction size analysis
            abs_amounts = abs(self.df[main_amount_col])
            small_tx = len(abs_amounts[abs_amounts <= abs_amounts.quantile(0.25)])
            medium_tx = len(abs_amounts[(abs_amounts > abs_amounts.quantile(0.25)) & 
                                      (abs_amounts <= abs_amounts.quantile(0.75))])
            large_tx = len(abs_amounts[abs_amounts > abs_amounts.quantile(0.75)])
            
            axes[1, 1].pie([small_tx, medium_tx, large_tx], 
                          labels=['Small', 'Medium', 'Large'], 
                          autopct='%1.1f%%')
            axes[1, 1].set_title('Transaction Size Distribution')
        
        plt.tight_layout()
        if save_plots:
            plt.savefig('financial_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()