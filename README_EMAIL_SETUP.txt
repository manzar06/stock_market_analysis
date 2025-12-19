Email Notification Setup Instructions
=====================================

To enable email notifications for stock alerts, follow these steps:

1. Install Flask-Mail:
   pip install flask-mail

2. Create a .env file in the project root with the following variables:

   # Email Configuration
   MAIL_SERVER=smtp.gmail.com
   MAIL_PORT=587
   MAIL_USE_TLS=True
   MAIL_USERNAME=your-email@gmail.com
   MAIL_PASSWORD=your-app-password
   MAIL_DEFAULT_SENDER=your-email@gmail.com
   ALERT_EMAIL_RECIPIENTS=recipient1@email.com,recipient2@email.com
   ENABLE_EMAIL_ALERTS=True

3. For Gmail:
   - Enable 2-Factor Authentication
   - Generate an App Password (not your regular password)
   - Use the App Password in MAIL_PASSWORD

4. For other email providers:
   - Gmail: smtp.gmail.com, port 587
   - Outlook: smtp-mail.outlook.com, port 587
   - Yahoo: smtp.mail.yahoo.com, port 587
   - Custom SMTP: Use your provider's SMTP settings

5. Multiple recipients:
   - Separate email addresses with commas in ALERT_EMAIL_RECIPIENTS
   - Example: user1@email.com,user2@email.com,user3@email.com

6. Disable email notifications:
   - Set ENABLE_EMAIL_ALERTS=False in .env file
   - Or leave it unset (defaults to False)

Note: Email notifications are optional. The system works without them.
App notifications (in the web interface) work regardless of email settings.

