"""
Bank Account System Implementation
ENGI9818 - Fall 2025
Complete implementation of BankAccount class with custom exceptions,
decorators, and comprehensive banking operations.
"""


# Custom Exception Hierarchy
class BankAccountError(Exception):
    """Base exception for bank account errors"""
    pass


class InsufficientFundsError(BankAccountError):
    """Raised when withdrawal amount exceeds balance"""
    pass


class InvalidAmountError(BankAccountError):
    """Raised when amount is invalid (negative or zero)"""
    pass


class InvalidAccountError(BankAccountError):
    """Raised when account operation is invalid"""
    pass


# Main BankAccount Class
class BankAccount:
    """
    A banking account system with deposit, withdrawal, and transfer operations.
    Supports transaction history tracking and multiple account creation methods.
    """
    
    _account_counter = 1000  # Class variable for auto-incrementing account numbers
    
    def __init__(self, account_holder, initial_balance=0, status="active"):
        """
        Initialize a new bank account.
        
        Args:
            account_holder (str): Name of the account holder
            initial_balance (float): Starting balance (default: 0)
            status (str): Account status - "active" or "inactive" (default: "active")
        
        Raises:
            InvalidAmountError: If initial_balance is negative
        """
        # Validate initial balance
        if initial_balance < 0:
            raise InvalidAmountError("Initial balance cannot be negative")
        
        # Set instance variables
        self._account_holder = account_holder
        self._balance = initial_balance
        self._status = status
        
        # Auto-increment and assign account number
        self._account_number = BankAccount._account_counter
        BankAccount._account_counter += 1
        
        # Initialize transaction history
        self._transaction_history = []
        
        # Log account creation
        if initial_balance > 0:
            self._transaction_history.append(
                f"Account created with initial balance: ${initial_balance:.2f}"
            )
    
    # Property Decorators (Getters)
    @property
    def balance(self):
        """Get current account balance"""
        return self._balance
    
    @property
    def account_holder(self):
        """Get account holder name"""
        return self._account_holder
    
    @property
    def account_number(self):
        """Get account number"""
        return self._account_number
    
    @property
    def status(self):
        """Get account status"""
        return self._status
    
    # Class Method Decorators (Alternative Constructors)
    @classmethod
    def from_balance(cls, account_holder, initial_balance):
        """
        Create a bank account with specified balance.
        
        Args:
            account_holder (str): Name of the account holder
            initial_balance (float): Starting balance
        
        Returns:
            BankAccount: New account instance
        """
        return cls(account_holder, initial_balance)
    
    @classmethod
    def from_string(cls, account_data):
        """
        Create a bank account from a string representation.
        
        Args:
            account_data (str): String in format "account_holder;balance;status"
        
        Returns:
            BankAccount: New account instance
        
        Raises:
            InvalidAccountError: If string format is invalid
        """
        try:
            parts = account_data.split(';')
            if len(parts) != 3:
                raise InvalidAccountError(
                    "Invalid account data format. Expected 'account_holder;balance;status'"
                )
            
            account_holder = parts[0].strip()
            balance = float(parts[1].strip())
            status = parts[2].strip()
            
            return cls(account_holder, balance, status)
        
        except (ValueError, IndexError) as e:
            raise InvalidAccountError(
                f"Invalid account data format: {str(e)}"
            )
    
    # Static Method Decorator
    @staticmethod
    def _validate_amount(amount):
        """
        Validate that an amount is a positive number.
        
        Args:
            amount: Value to validate
        
        Raises:
            InvalidAmountError: If amount is not numeric or is non-positive
        """
        # Check if amount is numeric
        if not isinstance(amount, (int, float)):
            raise InvalidAmountError(
                f"Amount must be a number, got {type(amount).__name__}"
            )
        
        # Check if amount is positive
        if amount <= 0:
            raise InvalidAmountError(
                f"Amount must be positive, got {amount}"
            )
    
    # Core Banking Methods
    def deposit(self, amount):
        """
        Deposit money into the account.
        
        Args:
            amount (float): Amount to deposit
        
        Returns:
            float: New balance after deposit
        
        Raises:
            InvalidAccountError: If account is not active
            InvalidAmountError: If amount is invalid
        """
        # Validate account status
        if self._status != "active":
            raise InvalidAccountError(
                f"Cannot deposit to {self._status} account"
            )
        
        # Validate amount
        self._validate_amount(amount)
        
        # Update balance
        self._balance += amount
        
        # Update transaction history
        self._transaction_history.append(
            f"Deposit: ${amount:.2f} | New balance: ${self._balance:.2f}"
        )
        
        return self._balance
    
    def withdraw(self, amount):
        """
        Withdraw money from the account.
        
        Args:
            amount (float): Amount to withdraw
        
        Returns:
            float: New balance after withdrawal
        
        Raises:
            InvalidAccountError: If account is not active
            InvalidAmountError: If amount is invalid
            InsufficientFundsError: If balance is insufficient
        """
        # Validate account status
        if self._status != "active":
            raise InvalidAccountError(
                f"Cannot withdraw from {self._status} account"
            )
        
        # Validate amount
        self._validate_amount(amount)
        
        # Check sufficient funds
        if amount > self._balance:
            raise InsufficientFundsError(
                f"Insufficient funds: attempted to withdraw ${amount:.2f}, "
                f"but balance is ${self._balance:.2f}"
            )
        
        # Update balance
        self._balance -= amount
        
        # Update transaction history
        self._transaction_history.append(
            f"Withdrawal: ${amount:.2f} | New balance: ${self._balance:.2f}"
        )
        
        return self._balance
    
    def transfer(self, amount, target_account):
        """
        Transfer money to another account.
        
        Args:
            amount (float): Amount to transfer
            target_account (BankAccount): Destination account
        
        Returns:
            bool: True if transfer successful
        
        Raises:
            InvalidAccountError: If accounts are invalid
            InvalidAmountError: If amount is invalid
            InsufficientFundsError: If balance is insufficient
        """
        # Validate target account
        if not isinstance(target_account, BankAccount):
            raise InvalidAccountError(
                "Target account must be a BankAccount instance"
            )
        
        # Validate target account status
        if target_account.status != "active":
            raise InvalidAccountError(
                f"Cannot transfer to {target_account.status} account"
            )
        
        # Perform withdrawal from source account
        self.withdraw(amount)
        
        # Perform deposit to target account
        target_account.deposit(amount)
        
        # Update transaction histories with transfer details
        self._transaction_history[-1] = (
            f"Transfer out: ${amount:.2f} to account {target_account.account_number} | "
            f"New balance: ${self._balance:.2f}"
        )
        
        target_account._transaction_history[-1] = (
            f"Transfer in: ${amount:.2f} from account {self.account_number} | "
            f"New balance: ${target_account.balance:.2f}"
        )
        
        return True
    
    def get_transaction_history(self):
        """
        Get a copy of the transaction history.
        
        Returns:
            list: Copy of transaction history
        """
        return self._transaction_history.copy()
    
    def __str__(self):
        """String representation of the account"""
        return (
            f"BankAccount(#{self._account_number}, "
            f"Holder: {self._account_holder}, "
            f"Balance: ${self._balance:.2f}, "
            f"Status: {self._status})"
        )
    
    def __repr__(self):
        """Developer-friendly representation"""
        return self.__str__()


# Testing Examples (for verification only - not part of submission)
if __name__ == "__main__":
    print("=== Bank Account System Test ===\n")
    
    # Create accounts using different constructors
    print("Creating accounts...")
    account1 = BankAccount("John Doe", 1000)
    account2 = BankAccount.from_balance("Jane Smith", 500)
    account3 = BankAccount.from_string("Bob Wilson;750;active")
    
    print(f"Account 1: {account1}")
    print(f"Account 2: {account2}")
    print(f"Account 3: {account3}\n")
    
    # Test basic operations
    print("Testing basic operations...")
    account1.deposit(200)
    print(f"After deposit: Balance = ${account1.balance:.2f}")
    
    account1.withdraw(100)
    print(f"After withdrawal: Balance = ${account1.balance:.2f}")
    
    account1.transfer(300, account2)
    print(f"After transfer: Account1 = ${account1.balance:.2f}, "
          f"Account2 = ${account2.balance:.2f}\n")
    
    # Test error conditions
    print("Testing error conditions...")
    try:
        account1.withdraw(2000)
    except InsufficientFundsError as e:
        print(f"✓ Expected error: {e}")
    
    try:
        account1.deposit(-50)
    except InvalidAmountError as e:
        print(f"✓ Expected error: {e}")
    
    # Display transaction history
    print("\n=== Transaction History for Account 1 ===")
    for transaction in account1.get_transaction_history():
        print(f"  {transaction}")
    
    print("\n=== All tests completed successfully! ===")