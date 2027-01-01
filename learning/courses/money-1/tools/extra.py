"""This book's own calculations, each small and pure. Every public function can be called from a `check` or a
`compute` expression. Tests: test_extra.py."""


def minimum_path(balance, yearly_rate, share=0.01, floor=35.0):
    """A card paid at its minimum every month, nothing new charged. The minimum is `share` of the balance plus the
    month's interest, and never less than `floor` (or the whole balance, if that is smaller).
    Returns (months, total interest, [the balance after each month])."""
    r, months, interest, path = yearly_rate / 12, 0, 0.0, []
    while balance > 0.005:
        charged = balance * r
        payment = min(max(balance * share + charged, floor), balance + charged)
        balance, months, interest = balance + charged - payment, months + 1, interest + charged
        path.append(balance)
        if months > 1200:
            raise ValueError("more than a hundred years")
    return months, interest, path


def minimum_months(balance, yearly_rate, share=0.01, floor=35.0):
    """How many months a card takes to clear at its minimum: minimum_months(4200, 0.24)."""
    return minimum_path(balance, yearly_rate, share, floor)[0]


def minimum_interest(balance, yearly_rate, share=0.01, floor=35.0):
    """The interest paid while a card is cleared at its minimum: minimum_interest(4200, 0.24)."""
    return minimum_path(balance, yearly_rate, share, floor)[1]


def balance_after(balance, yearly_rate, payment, months):
    """What is still owed after `months` fixed payments, interest added each month before the payment."""
    r = yearly_rate / 12
    for _ in range(months):
        balance = max(0.0, balance + balance * r - payment)
    return balance


def with_fee(amount, yearly_rate, fee, years):
    """A sum left to grow once a year at its rate less a yearly fee: with_fee(14000, 0.06, 0.0095, 30)."""
    return amount * (1 + yearly_rate - fee) ** years


def fee_share(yearly_rate, fee, years):
    """The share of the final sum a yearly fee took, against the same growth with no fee: fee_share(0.06, 0.0095, 30)."""
    return 1 - ((1 + yearly_rate - fee) / (1 + yearly_rate)) ** years
