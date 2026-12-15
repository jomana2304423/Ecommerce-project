"""Pure business rules for UTC timestamps and company-currency amounts."""
from calendar import monthrange
from datetime import timedelta


def term(kind, now, hours, previous_end=None):
    if kind == 'buy':
        return now, False
    if kind == 'rent' and hours > 0:
        return now, now + timedelta(hours=hours)
    if kind not in ('month', 'year'):
        raise ValueError('Invalid offer or rental duration')
    start = max(now, previous_end or now)
    year, month = divmod(start.month - 1 + (1 if kind == 'month' else 12), 12)
    year += start.year
    day = min(start.day, monthrange(year, month + 1)[1])
    return start, start.replace(year=year, month=month + 1, day=day)


def paid(state, order_state, total, comparison):
    return state == 'done' and order_state == 'sale' and total > 0 and comparison >= 0


def results(total, expenses, tax):
    profit = total - expenses
    net = profit - tax
    return profit, net, net * 100 / total if total else 0
