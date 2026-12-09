def iterative_total(price, days):
    total = 0

    for i in range(days):
        total += price

    return total


def recursive_total(price, days):
    if days == 0:
        return 0

    return price + recursive_total(price, days - 1)


price = 1500
days = 2

print("Rental Price: ₹", price)
print("Rental Days:", days)

print("Iterative Total: ₹", iterative_total(price, days))
print("Recursive Total: ₹", recursive_total(price, days))