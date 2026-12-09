from minsearch import TAU, value


def parabola_vertex(x, fx, w, fw, v, fv):
    if x == w or x == v or w == v:
        return None

    d1 = (fw - fx) / (w - x)
    d2 = (fv - fx) / (v - x)
    s2 = (d2 - d1) / (v - w)

    if s2 <= 0:
        return None

    s1 = d1 - s2 * (w - x)
    return x - s1 / (2 * s2)


def brent(f, a, b, eps, max_iter=500):
    saved = {}
    points = []
    value(f, a, saved, points)
    value(f, b, saved, points)

    x = a + (1 - TAU) * (b - a)
    fx = value(f, x, saved, points)
    w, v = x, x
    fw, fv = fx, fx

    previous_step = 0.0
    older_step = 0.0
    history = [(a, b)]
    step_types = []
    reason = "max_iter"
    iterations = 0

    for i in range(max_iter):
        if max(x - a, b - x) <= eps:
            reason = "accuracy"
            break

        middle = (a + b) / 2
        u = None
        step_type = "golden"

        if abs(older_step) > eps / 2:
            proposed = parabola_vertex(x, fx, w, fw, v, fv)
            if proposed is not None:
                step = proposed - x
                inside = a + eps / 2 < proposed < b - eps / 2
                shorter = abs(step) < abs(older_step) / 2
                if inside and shorter:
                    u = proposed
                    step_type = "parabolic"
                    older_step, previous_step = previous_step, step

        if u is None:
            if x >= middle:
                older_step = a - x
            else:
                older_step = b - x
            previous_step = (1 - TAU) * older_step
            u = x + previous_step

        if abs(u - x) < eps / 2:
            direction = previous_step
            if direction == 0:
                direction = middle - x
            if direction < 0:
                u = x - eps / 2
            else:
                u = x + eps / 2
            step_type += "+min-step"

        fu = value(f, u, saved, points)
        step_types.append(step_type)
        iterations += 1

        if fu <= fx:
            if u >= x:
                a = x
            else:
                b = x
            v, w, x = w, x, u
            fv, fw, fx = fw, fx, fu
        else:
            if u < x:
                a = u
            else:
                b = u
            if fu <= fw or w == x:
                v, fv, w, fw = w, fw, u, fu
            elif fu <= fv or v == x or v == w:
                v, fv = u, fu

        history.append((a, b))

    parabolic_count = step_types.count("parabolic")
    golden_count = 0
    for step_type in step_types:
        if step_type.startswith("golden"):
            golden_count += 1

    note = "параболических шагов: " + str(parabolic_count)
    note += ", золотых шагов: " + str(golden_count)
    return {
        "method": "brent",
        "x": x,
        "fx": fx,
        "a": a,
        "b": b,
        "length": b - a,
        "iters": iterations,
        "nf": len(saved),
        "reason": reason,
        "history": history,
        "trials": points[:],
        "note": note,
        "steps": [],
        "kinds": step_types,
    }


def square_function(x):
    return (x - 0.37) ** 2

def absolute_function(x):
    return abs(x - 0.37)

def fourth_power_function(x):
    return (x - 0.37) ** 4


if __name__ == "__main__":
    functions = [
        ("f3", square_function),
        ("f4", absolute_function),
        ("f5", fourth_power_function),
    ]
    for name, function in functions:
        answer = brent(function, -2, 2, 0.0001)
        print(name, "x =", answer["x"], "Nf =", answer["nf"],
              "причина остановки =", answer["reason"])
