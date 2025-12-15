"""
Flask Web Interface for Bank Account System
This file creates a web UI for the bank_account.py module
Run this to get a browser-based interface while keeping bank_account.py for submission

IMPORTANT: 
- Submit bank_account.py to Gradescope (not this file!)
- This file is just for the web UI

Installation:
pip install flask

Usage:
python app.py
Then open: http://localhost:5000
"""

from flask import Flask, render_template_string, request, jsonify
from bank_account import BankAccount, BankAccountError, InsufficientFundsError, InvalidAmountError, InvalidAccountError

app = Flask(__name__)

# Store accounts in memory (in a real app, use a database)
accounts = []

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bank Account System</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
        }

        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }

        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }

        .header p {
            font-size: 1.1em;
            opacity: 0.9;
        }

        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 20px;
        }

        .card {
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }

        .card h2 {
            color: #667eea;
            margin-bottom: 20px;
            font-size: 1.5em;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }

        .form-group {
            margin-bottom: 15px;
        }

        .form-group label {
            display: block;
            margin-bottom: 5px;
            color: #333;
            font-weight: 600;
        }

        .form-group input, .form-group select {
            width: 100%;
            padding: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 14px;
            transition: border-color 0.3s;
        }

        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: #667eea;
        }

        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 25px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            width: 100%;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }

        .btn:active {
            transform: translateY(0);
        }

        .btn-secondary {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            margin-top: 10px;
        }

        .accounts-list {
            max-height: 400px;
            overflow-y: auto;
        }

        .account-item {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 10px;
            border-left: 4px solid #667eea;
            transition: transform 0.2s;
        }

        .account-item:hover {
            transform: translateX(5px);
            box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        }

        .account-item h3 {
            color: #667eea;
            margin-bottom: 8px;
            font-size: 1.1em;
        }

        .account-info {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            font-size: 14px;
            color: #666;
        }

        .account-info span {
            display: flex;
            align-items: center;
        }

        .account-info strong {
            color: #333;
            margin-right: 5px;
        }

        .balance {
            color: #28a745;
            font-weight: bold;
            font-size: 1.2em;
        }

        .status-active {
            color: #28a745;
            font-weight: bold;
        }

        .status-inactive {
            color: #dc3545;
            font-weight: bold;
        }

        .transaction-history {
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }

        .transaction-item {
            background: #f8f9fa;
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 8px;
            font-size: 14px;
            border-left: 3px solid #667eea;
        }

        .alert {
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 15px;
            font-weight: 500;
        }

        .alert-success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }

        .alert-error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }

        .operations-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
        }

        @media (max-width: 768px) {
            .main-content {
                grid-template-columns: 1fr;
            }
            
            .operations-grid {
                grid-template-columns: 1fr;
            }
        }

        .no-accounts {
            text-align: center;
            color: #999;
            padding: 30px;
            font-style: italic;
        }

        .refresh-btn {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            margin-bottom: 15px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏦 Bank Account System</h1>
            <p>ENGI9818 - Fall 2025 | Web Interface (Powered by Python Flask + bank_account.py)</p>
        </div>

        <div id="alertContainer"></div>

        <button class="btn refresh-btn" onclick="loadAccounts()">🔄 Refresh All Data</button>

        <div class="main-content">
            <!-- Create Account Section -->
            <div class="card">
                <h2>➕ Create New Account</h2>
                <div class="form-group">
                    <label>Account Holder Name:</label>
                    <input type="text" id="holderName" placeholder="Enter full name">
                </div>
                <div class="form-group">
                    <label>Initial Balance:</label>
                    <input type="number" id="initialBalance" placeholder="0.00" step="0.01" min="0" value="0">
                </div>
                <div class="form-group">
                    <label>Account Status:</label>
                    <select id="accountStatus">
                        <option value="active">Active</option>
                        <option value="inactive">Inactive</option>
                    </select>
                </div>
                <button class="btn" onclick="createAccount()">Create Account</button>
                <button class="btn btn-secondary" onclick="createFromString()">Create from String</button>
            </div>

            <!-- Accounts List -->
            <div class="card">
                <h2>📋 All Accounts</h2>
                <div class="accounts-list" id="accountsList">
                    <div class="no-accounts">Loading accounts...</div>
                </div>
            </div>
        </div>

        <!-- Banking Operations -->
        <div class="main-content operations-grid">
            <!-- Deposit -->
            <div class="card">
                <h2>💰 Deposit</h2>
                <div class="form-group">
                    <label>Select Account:</label>
                    <select id="depositAccount"></select>
                </div>
                <div class="form-group">
                    <label>Amount:</label>
                    <input type="number" id="depositAmount" placeholder="0.00" step="0.01" min="0.01">
                </div>
                <button class="btn" onclick="deposit()">Deposit</button>
            </div>

            <!-- Withdraw -->
            <div class="card">
                <h2>💸 Withdraw</h2>
                <div class="form-group">
                    <label>Select Account:</label>
                    <select id="withdrawAccount"></select>
                </div>
                <div class="form-group">
                    <label>Amount:</label>
                    <input type="number" id="withdrawAmount" placeholder="0.00" step="0.01" min="0.01">
                </div>
                <button class="btn" onclick="withdraw()">Withdraw</button>
            </div>

            <!-- Transfer -->
            <div class="card" style="grid-column: span 2;">
                <h2>🔄 Transfer Money</h2>
                <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 15px;">
                    <div class="form-group">
                        <label>From Account:</label>
                        <select id="transferFrom"></select>
                    </div>
                    <div class="form-group">
                        <label>To Account:</label>
                        <select id="transferTo"></select>
                    </div>
                    <div class="form-group">
                        <label>Amount:</label>
                        <input type="number" id="transferAmount" placeholder="0.00" step="0.01" min="0.01">
                    </div>
                </div>
                <button class="btn" onclick="transfer()">Transfer</button>
            </div>
        </div>

        <!-- Transaction History -->
        <div class="transaction-history">
            <h2 style="color: #667eea; margin-bottom: 20px;">📜 Transaction History</h2>
            <div class="form-group">
                <label>Select Account to View History:</label>
                <select id="historyAccount" onchange="showHistory()"></select>
            </div>
            <div id="historyList">
                <div class="no-accounts">Select an account to view transaction history</div>
            </div>
        </div>
    </div>

    <script>
        function showAlert(message, type = 'success') {
            const alertContainer = document.getElementById('alertContainer');
            const alert = document.createElement('div');
            alert.className = `alert alert-${type}`;
            alert.textContent = message;
            alertContainer.appendChild(alert);

            setTimeout(() => {
                alert.remove();
            }, 5000);
        }

        async function loadAccounts() {
            try {
                const response = await fetch('/api/accounts');
                const data = await response.json();
                
                const list = document.getElementById('accountsList');
                
                if (data.accounts.length === 0) {
                    list.innerHTML = '<div class="no-accounts">No accounts created yet</div>';
                } else {
                    list.innerHTML = data.accounts.map(acc => `
                        <div class="account-item">
                            <h3>${acc.account_holder}</h3>
                            <div class="account-info">
                                <span><strong>Account #:</strong> ${acc.account_number}</span>
                                <span><strong>Balance:</strong> <span class="balance">$${acc.balance.toFixed(2)}</span></span>
                                <span><strong>Status:</strong> <span class="status-${acc.status}">${acc.status}</span></span>
                            </div>
                        </div>
                    `).join('');
                }

                updateDropdowns(data.accounts);
            } catch (error) {
                showAlert('Error loading accounts: ' + error.message, 'error');
            }
        }

        function updateDropdowns(accounts) {
            const dropdowns = ['depositAccount', 'withdrawAccount', 'transferFrom', 'transferTo', 'historyAccount'];
            
            dropdowns.forEach(id => {
                const select = document.getElementById(id);
                select.innerHTML = accounts.length === 0 
                    ? '<option value="">No accounts available</option>'
                    : accounts.map(acc => 
                        `<option value="${acc.account_number}">#${acc.account_number} - ${acc.account_holder} ($${acc.balance.toFixed(2)})</option>`
                    ).join('');
            });
        }

        async function createAccount() {
            try {
                const holder = document.getElementById('holderName').value.trim();
                const balance = parseFloat(document.getElementById('initialBalance').value) || 0;
                const status = document.getElementById('accountStatus').value;

                if (!holder) {
                    throw new Error("Please enter account holder name");
                }

                const response = await fetch('/api/create', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({holder, balance, status})
                });

                const data = await response.json();
                
                if (data.success) {
                    showAlert(data.message, 'success');
                    document.getElementById('holderName').value = '';
                    document.getElementById('initialBalance').value = '0';
                    loadAccounts();
                } else {
                    showAlert(data.error, 'error');
                }
            } catch (e) {
                showAlert(e.message, 'error');
            }
        }

        async function createFromString() {
            const input = prompt('Enter account data in format:\\nname;balance;status\\n\\nExample: John Doe;1000;active');
            
            if (input) {
                try {
                    const response = await fetch('/api/create_from_string', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({data: input})
                    });

                    const data = await response.json();
                    
                    if (data.success) {
                        showAlert(data.message, 'success');
                        loadAccounts();
                    } else {
                        showAlert(data.error, 'error');
                    }
                } catch (e) {
                    showAlert(e.message, 'error');
                }
            }
        }

        async function deposit() {
            try {
                const accountNum = parseInt(document.getElementById('depositAccount').value);
                const amount = parseFloat(document.getElementById('depositAmount').value);

                const response = await fetch('/api/deposit', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({account_number: accountNum, amount})
                });

                const data = await response.json();
                
                if (data.success) {
                    showAlert(data.message, 'success');
                    document.getElementById('depositAmount').value = '';
                    loadAccounts();
                } else {
                    showAlert(data.error, 'error');
                }
            } catch (e) {
                showAlert(e.message, 'error');
            }
        }

        async function withdraw() {
            try {
                const accountNum = parseInt(document.getElementById('withdrawAccount').value);
                const amount = parseFloat(document.getElementById('withdrawAmount').value);

                const response = await fetch('/api/withdraw', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({account_number: accountNum, amount})
                });

                const data = await response.json();
                
                if (data.success) {
                    showAlert(data.message, 'success');
                    document.getElementById('withdrawAmount').value = '';
                    loadAccounts();
                } else {
                    showAlert(data.error, 'error');
                }
            } catch (e) {
                showAlert(e.message, 'error');
            }
        }

        async function transfer() {
            try {
                const fromNum = parseInt(document.getElementById('transferFrom').value);
                const toNum = parseInt(document.getElementById('transferTo').value);
                const amount = parseFloat(document.getElementById('transferAmount').value);

                if (fromNum === toNum) {
                    throw new Error("Cannot transfer to the same account");
                }

                const response = await fetch('/api/transfer', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({from_account: fromNum, to_account: toNum, amount})
                });

                const data = await response.json();
                
                if (data.success) {
                    showAlert(data.message, 'success');
                    document.getElementById('transferAmount').value = '';
                    loadAccounts();
                } else {
                    showAlert(data.error, 'error');
                }
            } catch (e) {
                showAlert(e.message, 'error');
            }
        }

        async function showHistory() {
            const accountNum = parseInt(document.getElementById('historyAccount').value);
            const historyList = document.getElementById('historyList');

            try {
                const response = await fetch(`/api/history/${accountNum}`);
                const data = await response.json();

                if (data.success) {
                    if (data.history.length === 0) {
                        historyList.innerHTML = '<div class="no-accounts">No transactions yet</div>';
                    } else {
                        historyList.innerHTML = data.history.map(transaction => 
                            `<div class="transaction-item">${transaction}</div>`
                        ).join('');
                    }
                } else {
                    historyList.innerHTML = '<div class="no-accounts">Select an account to view history</div>';
                }
            } catch (e) {
                historyList.innerHTML = '<div class="no-accounts">Error loading history</div>';
            }
        }

        // Initialize on load
        loadAccounts();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/accounts')
def get_accounts():
    accounts_data = [{
        'account_number': acc.account_number,
        'account_holder': acc.account_holder,
        'balance': acc.balance,
        'status': acc.status
    } for acc in accounts]
    return jsonify({'accounts': accounts_data})

@app.route('/api/create', methods=['POST'])
def create_account():
    try:
        data = request.json
        account = BankAccount(data['holder'], data['balance'], data['status'])
        accounts.append(account)
        return jsonify({
            'success': True,
            'message': f'Account created successfully! Account #{account.account_number}'
        })
    except BankAccountError as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/create_from_string', methods=['POST'])
def create_from_string():
    try:
        data = request.json
        account = BankAccount.from_string(data['data'])
        accounts.append(account)
        return jsonify({
            'success': True,
            'message': f'Account created from string! Account #{account.account_number}'
        })
    except BankAccountError as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/deposit', methods=['POST'])
def api_deposit():
    try:
        data = request.json
        account = next((acc for acc in accounts if acc.account_number == data['account_number']), None)
        if not account:
            raise InvalidAccountError("Account not found")
        
        new_balance = account.deposit(data['amount'])
        return jsonify({
            'success': True,
            'message': f'Deposited ${data["amount"]:.2f}. New balance: ${new_balance:.2f}'
        })
    except BankAccountError as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/withdraw', methods=['POST'])
def api_withdraw():
    try:
        data = request.json
        account = next((acc for acc in accounts if acc.account_number == data['account_number']), None)
        if not account:
            raise InvalidAccountError("Account not found")
        
        new_balance = account.withdraw(data['amount'])
        return jsonify({
            'success': True,
            'message': f'Withdrew ${data["amount"]:.2f}. New balance: ${new_balance:.2f}'
        })
    except BankAccountError as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/transfer', methods=['POST'])
def api_transfer():
    try:
        data = request.json
        from_account = next((acc for acc in accounts if acc.account_number == data['from_account']), None)
        to_account = next((acc for acc in accounts if acc.account_number == data['to_account']), None)
        
        if not from_account or not to_account:
            raise InvalidAccountError("Account not found")
        
        from_account.transfer(data['amount'], to_account)
        return jsonify({
            'success': True,
            'message': f'Transferred ${data["amount"]:.2f} from #{data["from_account"]} to #{data["to_account"]}'
        })
    except BankAccountError as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/history/<int:account_number>')
def get_history(account_number):
    account = next((acc for acc in accounts if acc.account_number == account_number), None)
    if not account:
        return jsonify({'success': False})
    
    return jsonify({
        'success': True,
        'history': account.get_transaction_history()
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🏦 Bank Account System - Web Interface Starting...")
    print("="*60)
    print("\n📝 IMPORTANT NOTES:")
    print("   1. This web app uses your bank_account.py module")
    print("   2. Submit bank_account.py to Gradescope (NOT this file!)")
    print("   3. This is just for visualization and testing")
    print("\n🌐 Open your browser and go to: http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, port=5000)