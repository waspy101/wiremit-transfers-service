from decimal import Decimal, ROUND_HALF_UP

# Fee rule: 3% of the amount, but never less than USD 2.00.
#
# Problems in the original function:
#   1. amount * 0.3 is 30%, it should be 0.03 (3%)
#   2. `fee == 2` only compares, it needs `fee = 2` to assign
#   3. round(fee) removes the cents, money needs 2 decimal places
#   4. floats can be slightly inaccurate, so I use Decimal for money


def calculate_fee(amount):
    amount = Decimal(str(amount))
    fee = (amount * Decimal("0.03")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if fee < Decimal("2.00"):
        fee = Decimal("2.00")
    return fee
