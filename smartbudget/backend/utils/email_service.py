import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from datetime import datetime

class EmailService:
    def __init__(self):
        # Email configuration - using environment variables
        # Note: For Gmail, you need to use an App Password, not your regular password
        # Visit https://myaccount.google.com/apppasswords to generate an App Password
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.sender_email = os.getenv("SMTP_USERNAME", "your_email@gmail.com")
        self.sender_password = os.getenv("SMTP_PASSWORD", "your_app_password")
    
    def send_alert_email(self, recipient_email: str, subject: str, message: str) -> bool:
        """
        Send an alert email to the user
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = subject
            
            # Add body to email
            msg.attach(MIMEText(message, 'plain'))
            
            # Create SMTP session
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()  # Enable security
            server.login(self.sender_email, self.sender_password)
            
            # Send email
            text = msg.as_string()
            server.sendmail(self.sender_email, recipient_email, text)
            server.quit()
            
            print(f"Email sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False
    
    def send_budget_alert(self, recipient_email: str, category: str, budget_amount: float, 
                         spent_amount: float, remaining_amount: float, percentage_used: float) -> bool:
        """
        Send a budget alert email
        """
        subject = f"SmartBudget Alert: {category.capitalize()} Budget Warning"
        
        message = f"""
Hello,

This is a budget alert from SmartBudget.

Category: {category.capitalize()}
Budget Amount: ${budget_amount:.2f}
Amount Spent: ${spent_amount:.2f}
Amount Remaining: ${remaining_amount:.2f}
Percentage Used: {percentage_used:.1f}%

"""
        
        if percentage_used >= 100:
            message += "⚠️ ALERT: You have exceeded your budget for this category!\n\n"
        elif percentage_used >= 90:
            message += "⚠️ WARNING: You are close to exceeding your budget for this category!\n\n"
        elif percentage_used >= 75:
            message += "ℹ️ NOTICE: You have used a significant portion of your budget for this category.\n\n"
        
        message += """
Please review your expenses and adjust your spending accordingly.

Best regards,
SmartBudget Team
        """
        
        return self.send_alert_email(recipient_email, subject, message)
    
    def send_monthly_summary(self, recipient_email: str, total_spent: float, 
                           total_budgeted: float, remaining_budget: float, 
                           percentage_used: float, expense_count: int) -> bool:
        """
        Send a monthly summary email
        """
        subject = f"SmartBudget Monthly Summary - {datetime.now().strftime('%B %Y')}"
        
        message = f"""
Hello,

This is your monthly budget summary from SmartBudget for {datetime.now().strftime('%B %Y')}.

Total Spent: ${total_spent:.2f}
Total Budgeted: ${total_budgeted:.2f}
Budget Remaining: ${remaining_budget:.2f}
Percentage Used: {percentage_used:.1f}%
Number of Expenses: {expense_count}

"""
        
        if percentage_used >= 100:
            message += "⚠️ ALERT: You have exceeded your total monthly budget!\n\n"
        elif percentage_used >= 90:
            message += "⚠️ WARNING: You are close to exceeding your total monthly budget!\n\n"
        elif percentage_used >= 75:
            message += "ℹ️ NOTICE: You have used a significant portion of your total monthly budget.\n\n"
        else:
            message += "✅ GOOD: You are within your budget for this month.\n\n"
        
        message += """
Keep up the good work managing your finances!

Best regards,
SmartBudget Team
        """
        
        return self.send_alert_email(recipient_email, subject, message)
    
    def send_welcome_email(self, recipient_email: str, user_name: str) -> bool:
        """
        Send a welcome email to new users
        """
        subject = "Welcome to SmartBudget!"
        
        message = f"""
Hello {user_name},

Welcome to SmartBudget, your AI-powered expense tracking and budget prediction tool!

With SmartBudget, you can:
- Track your expenses in real-time
- Set and manage budgets for different categories
- Receive AI-powered predictions about your spending patterns
- Get alerts when you're close to exceeding your budgets
- Generate detailed financial reports

We'll send you email notifications based on your budget alerts and monthly summaries.

If you have any questions, feel free to reach out to our support team.

Happy budgeting!

Best regards,
SmartBudget Team
        """
        
        return self.send_alert_email(recipient_email, subject, message)