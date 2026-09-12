
class Account(float):
    """Custom float class that stores account metadata."""

    def __new__(cls, value, code, description):
        return super().__new__(cls, value)

    def __init__(self, value, code: str, description: str):
        self.code = code
        self.description = description
        self.num_accounts = 1

    def __repr__(self):
        return f"Account: {self.code}\nDescription: {self.description}\nValue: {self.real:,.8f}"

    def _operate(self, operator: str, other):
        result_value = eval(f"{self.real}{operator.format(float(other))}")

        if isinstance(other, Account):
            self.num_accounts += 1
            other_code = f"({other.code})" if other.num_accounts > 1 else other.code
            other_desc = f"({other.description})" if other.num_accounts > 1 else other.description

            new_code = f"{self.code} {operator.format(other_code)}"
            new_desc = f"{self.description} {operator.format(other_desc)}"
        elif isinstance(other, (float, int)):
            if other == 0:
                return self
            self.num_accounts += 1
            new_code = f"{self.code} {operator.format(other)}"
            new_desc = f"{self.description} {operator.format(other)}"
        else:
            raise ValueError("Invalid operand type")

        new_account = Account(result_value, new_code, new_desc)
        new_account.num_accounts = self.num_accounts
        return new_account

    def _transform(self, expr: str):
        return Account(eval(expr.format(self.real)), expr.format(self.code), expr.format(self.description))

    def __add__(self, other):
        return self._operate("+ {}", other)

    def __radd__(self, other):
        return self._operate("+ {}", other)

    def __sub__(self, other):
        return self._operate("- {}", other)

    def __mul__(self, other):
        return self._operate("* {}", other)

    def __truediv__(self, other):
        return self._operate("/ {}", other)

    def __abs__(self):
        return self._transform("abs({})")

