import math

TAU = (math.sqrt(5) - 1) / 2


def value(f, x, saved, points):
    if x not in saved:
        saved[x] = f(x)
        points.append(x)
    return saved[x]


def make_result(method, f, a, b, iters, reason, history, saved, points,
                note="", steps=None):
    x = (a + b) / 2
    fx = value(f, x, saved, points)
    return {
        "method": method,
        "x": x,
        "fx": fx,
        "a": a,
        "b": b,
        "length": b - a,
        "iters": iters,
        "nf": len(saved),
        "reason": reason,
        "history": history,
        "trials": points[:],
        "note": note,
        "steps": steps or [],
    }


def fib_numbers(n):
    numbers = [0, 1, 1]
    while len(numbers) <= n:
        numbers.append(numbers[-1] + numbers[-2])
    return numbers


def grid(f, a, b, eps=None, budget=None, limit=100000):
    saved = {}
    points = []
    length = b - a

    if eps is not None:
        segments = math.ceil(length / eps)
        count = segments + 1
        if count > limit:
            return {
                "method": "grid", "x": None, "fx": None, "a": a, "b": b,
                "length": length, "iters": 0, "nf": 0,
                "reason": "limit exceeded", "history": [(a, b)],
                "trials": [], "note": f"теоретически нужно {count} узлов",
                "steps": [],
            }
    else:
        count = budget - 1
        if count < 2:
            raise ValueError("Для сетки нужно не меньше 3 обращений")

    xs = []
    ys = []
    for i in range(count):
        x = a + i * length / (count - 1)
        xs.append(x)
    xs[-1] = b

    for x in xs:
        ys.append(value(f, x, saved, points))

    best = ys.index(min(ys))
    left = max(best - 1, 0)
    right = min(best + 1, count - 1)
    low, high = xs[left], xs[right]
    reason = "accuracy" if eps is not None else "budget"
    return make_result("grid", f, low, high, count, reason,
                       [(a, b), (low, high)], saved, points)


def dichotomy(f, a, b, eps=None, budget=None, delta=None):
    saved = {}
    points = []
    value(f, a, saved, points)
    value(f, b, saved, points)

    if delta is None:
        if eps is not None:
            delta = eps
        else:
            delta = (b - a) * 0.000001

    max_steps = None
    if budget is not None:
        max_steps = max((budget - 3) // 2, 0)

    history = [(a, b)]
    steps = []
    count = 0
    reason = "budget"

    while True:
        length = b - a
        if eps is not None and length <= 2 * eps:
            reason = "accuracy"
            break
        if max_steps is not None and count >= max_steps:
            reason = "budget"
            break

        middle = (a + b) / 2
        c = middle - delta / 2
        d = middle + delta / 2
        if not (a < c < d < b):
            reason = "round-off"
            break

        fc = value(f, c, saved, points)
        fd = value(f, d, saved, points)
        left_part = fc <= fd
        steps.append((c, d, fc, fd, left_part))

        if left_part:
            b = d
        else:
            a = c
        count += 1
        history.append((a, b))
        if b - a >= length:
            reason = "stall"
            break

    return make_result("dichotomy", f, a, b, count, reason, history,
                       saved, points, f"delta={delta:g}", steps)


def golden(f, a, b, eps=None, budget=None):
    saved = {}
    points = []
    value(f, a, saved, points)
    value(f, b, saved, points)

    max_steps = None
    if budget is not None:
        max_steps = max(budget - 4, 0)

    history = [(a, b)]
    steps = []
    count = 0
    c = None
    d = None
    reason = "budget"

    while True:
        length = b - a
        if eps is not None and length <= 2 * eps:
            reason = "accuracy"
            break
        if max_steps is not None and count >= max_steps:
            reason = "budget"
            break

        if c is None:
            c = b - TAU * length
            d = a + TAU * length
        if not (a < c < d < b):
            reason = "round-off"
            break

        fc = value(f, c, saved, points)
        fd = value(f, d, saved, points)
        left_part = fc <= fd
        steps.append((c, d, fc, fd, left_part))

        if left_part:
            b, d = d, c
            c = b - TAU * (b - a)
        else:
            a, c = c, d
            d = a + TAU * (b - a)

        count += 1
        history.append((a, b))

    return make_result("golden", f, a, b, count, reason, history,
                       saved, points, steps=steps)


def fibonacci(f, a, b, eps=None, budget=None, delta_ratio=0.1):
    saved = {}
    points = []
    value(f, a, saved, points)
    value(f, b, saved, points)
    start_length = b - a
    history = [(a, b)]
    steps = []
    count = 0

    if eps is not None:
        if start_length <= 2 * eps:
            return make_result("fibonacci", f, a, b, 0, "accuracy",
                               history, saved, points, "m=0")
        delta = delta_ratio * eps
        numbers = fib_numbers(3)
        m = 3
        while start_length / numbers[m] + delta > 2 * eps:
            m += 1
            numbers = fib_numbers(m)
        reason = "accuracy"
    else:
        m = budget - 2
        if m < 3:
            return make_result("fibonacci", f, a, b, 0, "budget",
                               history, saved, points, "m<3")
        numbers = fib_numbers(m)
        delta = delta_ratio * start_length / numbers[m]
        reason = "budget"

    unit = start_length / numbers[m]
    middle_point = None

    if m >= 4:
        c = a + numbers[m - 2] * unit
        d = a + numbers[m - 1] * unit
        j = m
        while j > 3:
            if not (a < c < d < b):
                return make_result("fibonacci", f, a, b, count,
                                   "round-off", history, saved, points,
                                   f"m={m}", steps)

            fc = value(f, c, saved, points)
            fd = value(f, d, saved, points)
            left_part = fc <= fd
            steps.append((c, d, fc, fd, left_part))

            if left_part:
                b, d, middle_point = d, c, c
                c = a + numbers[j - 3] * unit
            else:
                a, c, middle_point = c, d, d
                d = a + numbers[j - 2] * unit

            count += 1
            history.append((a, b))
            j -= 1
    else:
        middle_point = (a + b) / 2

    second_point = middle_point + delta
    if not (a < middle_point < second_point < b):
        return make_result("fibonacci", f, a, b, count, "round-off",
                           history, saved, points, f"m={m}", steps)

    fm = value(f, middle_point, saved, points)
    f2 = value(f, second_point, saved, points)
    left_part = fm <= f2
    steps.append((middle_point, second_point, fm, f2, left_part))
    if left_part:
        b = second_point
    else:
        a = middle_point
    count += 1
    history.append((a, b))

    note = f"m={m}, F_m={numbers[m]}, delta={delta:g}"
    return make_result("fibonacci", f, a, b, count, reason, history,
                       saved, points, note, steps)


METHODS = {
    "grid": grid,
    "dichotomy": dichotomy,
    "golden": golden,
    "fibonacci": fibonacci,
}


def example_function(x):
    return (x - 0.37) ** 2


if __name__ == "__main__":
    names = ["grid", "dichotomy", "golden", "fibonacci"]
    for name in names:
        result = METHODS[name](example_function, -2, 2, eps=0.0001)
        print(name, "x =", result["x"], "Nf =", result["nf"],
              "длина =", result["length"])
