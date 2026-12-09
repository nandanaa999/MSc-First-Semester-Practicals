class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if len(self.items) == 0:
            return None
        return self.items.pop()

    def peek(self):
        if len(self.items) == 0:
            return None
        return self.items[-1]

    def is_empty(self):
        return len(self.items) == 0


def precedence(operator):
    if operator in ("+", "-"):
        return 1
    if operator in ("*", "/"):
        return 2
    return 0


def infix_to_postfix(expression):
    stack = Stack()
    postfix = []

    for token in expression.split():

        if token.isdigit():
            postfix.append(token)

        elif token == "(":
            stack.push(token)

        elif token == ")":
            while not stack.is_empty() and stack.peek() != "(":
                postfix.append(stack.pop())

            stack.pop()

        else:
            while (
                not stack.is_empty()
                and stack.peek() != "("
                and precedence(stack.peek()) >= precedence(token)
            ):
                postfix.append(stack.pop())

            stack.push(token)

    while not stack.is_empty():
        postfix.append(stack.pop())

    return " ".join(postfix)


# Example rental cost calculation
expression = "500 + 200 * 2"

print("Infix Expression:", expression)

result = infix_to_postfix(expression)

print("Postfix Expression:", result)
