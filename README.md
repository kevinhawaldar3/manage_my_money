Manage My Money is a desktop application that builds you a personal budget based on your income and costs of living, tracks spending via connecting to your bank account using Plaid, and sends notifications to help you stick to it

FEATURES:
  The budget is created using a 50/30/20 method. That's 50% towards rent, utilities, groceries, gas, and other life essentials, 30% to put into a savings account or investment portfolio, and 20% left over for personal use.
  Automated transaction imports when connecting your bank account via Plaid, or fully manual entry if preferred.
  Categorization of purchases to determine which transactions belong in which category, subscriptions, entertainment, dining all tracked separately from groceries, utilities, gas, etc.
  Spending notifications to let the user know how much money is left in their personal use portion per week.
  Monthly spending reports to track where majority of your income is going outside of essential purchases.
  Subscription tracking for gym memberships, streaming services, and other services.
  A no stable income option to estimate how long your current savings can hold over.

TECH USED:
  Python, Tkinter(GUI), SQLite(local storage), Plaid(bank connection), Flask(host for plaid widget), matplotlib(monthly report charts), plyer(desktop notifications), keyring(secure credential storage).

SET UP:
  In the terminal, run:
    python -m venv venv
    venv\Scripts\activate(windowsOS)  source venv/bin/activate(macOS/Linux)
    pip install -r "requirements.txt"
    python main.py
  Enter your financial information into the app and the budget will be calculated automatically.
  Connect your bank account and you're good to go!
