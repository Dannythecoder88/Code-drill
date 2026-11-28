"""Loop-focused problem families."""

from gen_core import mcq, frq, numeric_distractors, str_distractors, EASY, MEDIUM, HARD

T = "Loops"


def f_iteration_count(rng, out):
    for _ in range(50):
        kind = rng.choice(["simple", "step", "down", "condition", "nested_sq",
                           "nested_tri"])
        if kind == "simple":
            a = rng.randint(0, 4)
            b = rng.randint(a + 3, a + 15)
            val = len(range(a, b))
            code = f"for (int i = {a}; i < {b}; i++) {{\n    count++;\n}}"
            why = (f"i runs {a}, {a + 1}, ..., {b - 1}. That is {b} - {a} = {val} "
                   f"iterations (the upper bound is exclusive).")
            pool = [val + 1, val - 1, b]
        elif kind == "step":
            a = rng.randint(0, 3)
            b = rng.randint(a + 6, a + 25)
            s = rng.randint(2, 5)
            val = len(range(a, b, s))
            code = f"for (int i = {a}; i < {b}; i += {s}) {{\n    count++;\n}}"
            why = (f"i takes {list(range(a, b, s))} — {val} values. In general "
                   f"ceil(({b} - {a}) / {s}) = {val}.")
            pool = [(b - a) // s, val + 1, b - a]
        elif kind == "down":
            a = rng.randint(6, 25)
            b = rng.randint(0, a - 4)
            val = len(range(a, b, -1))
            code = f"for (int i = {a}; i > {b}; i--) {{\n    count++;\n}}"
            why = (f"Counting down from {a} while i > {b} gives i = {a}..{b + 1}, "
                   f"which is {val} iterations.")
            pool = [val + 1, val - 1, a]
        elif kind == "condition":
            a = rng.randint(1, 5)
            b = rng.randint(a + 4, a + 20)
            val = len(range(a, b + 1))
            code = f"for (int i = {a}; i <= {b}; i++) {{\n    count++;\n}}"
            why = (f"`<=` makes the bound **inclusive**: i runs {a}..{b}, so "
                   f"{b} - {a} + 1 = {val} iterations.")
            pool = [b - a, val + 1, b]
        elif kind == "nested_sq":
            a = rng.randint(3, 8)
            b = rng.randint(3, 8)
            val = a * b
            code = (f"for (int i = 0; i < {a}; i++) {{\n"
                    f"    for (int j = 0; j < {b}; j++) {{\n"
                    "        count++;\n    }\n}")
            why = (f"The inner loop runs {b} times for each of the {a} outer "
                   f"iterations: {a} x {b} = {val}.")
            pool = [a + b, val - a, a * b + a]
        else:
            a = rng.randint(4, 9)
            val = a * (a + 1) // 2
            code = (f"for (int i = 0; i < {a}; i++) {{\n"
                    "    for (int j = 0; j <= i; j++) {\n"
                    "        count++;\n    }\n}")
            why = (f"The inner loop runs i + 1 times, so the total is "
                   f"1 + 2 + ... + {a} = {a}({a} + 1)/2 = {val}. This is the classic "
                   f"triangular-nested-loop pattern, still O(n^2).")
            pool = [a * a, val - a, a * (a - 1) // 2]
        ch = [val] + numeric_distractors(val, rng, 3, pool)
        p = mcq(T, EASY if "nested" not in kind else MEDIUM,
                "Counting iterations",
                "How many times does `count++` execute?", ch, val, why,
                code=code, lang="java", tags=["loops", "counting"])
        if p:
            out.append(p)


def f_while_traces(rng, out):
    for _ in range(46):
        kind = rng.choice(["collatz", "double", "gcd", "digits", "dowhile"])
        if kind == "collatz":
            n = rng.randint(3, 27)
            steps = 0
            v = n
            while v != 1:
                v = v // 2 if v % 2 == 0 else 3 * v + 1
                steps += 1
            code = (f"int n = {n};\nint steps = 0;\nwhile (n != 1) {{\n"
                    "    if (n % 2 == 0) n = n / 2;\n    else n = 3 * n + 1;\n"
                    "    steps++;\n}\nSystem.out.println(steps);")
            val = steps
            why = (f"This is the Collatz sequence starting at {n}; it reaches 1 after "
                   f"{steps} steps.")
            pool = [steps + 1, n, steps // 2]
        elif kind == "double":
            limit = rng.choice([100, 500, 1000, 2000])
            v = 1
            c = 0
            while v < limit:
                v *= 2
                c += 1
            code = (f"int v = 1;\nint c = 0;\nwhile (v < {limit}) {{\n"
                    "    v *= 2;\n    c++;\n}\nSystem.out.println(c);")
            val = c
            why = (f"v doubles each pass: 1, 2, 4, ... The first power of two that is "
                   f"at least {limit} is {v}, reached after {c} doublings. This is why "
                   f"repeated halving/doubling gives O(log n).")
            pool = [c + 1, c - 1, limit // 2]
        elif kind == "gcd":
            a = rng.randint(12, 200)
            b = rng.randint(6, 120)
            x, y = a, b
            while y != 0:
                x, y = y, x % y
            code = (f"int a = {a}, b = {b};\nwhile (b != 0) {{\n"
                    "    int t = b;\n    b = a % b;\n    a = t;\n}\n"
                    "System.out.println(a);")
            val = x
            why = (f"This is Euclid's algorithm; it leaves the greatest common divisor "
                   f"of {a} and {b} in `a`, which is {x}.")
            pool = [a * b // x, min(a, b), abs(a - b)]
        elif kind == "digits":
            n = rng.randint(1000, 999999)
            c = len(str(n))
            code = (f"int n = {n};\nint c = 0;\nwhile (n > 0) {{\n"
                    "    n /= 10;\n    c++;\n}\nSystem.out.println(c);")
            val = c
            why = (f"Each pass strips one digit via integer division, so this counts "
                   f"the digits of {n}: {c}. Note that n = 0 would print 0.")
            pool = [c + 1, c - 1, sum(int(d) for d in str(n))]
        else:
            n = rng.randint(1, 5)
            total = 0
            i = 10
            while True:
                total += i
                i += n
                if not i < 10:
                    break
            code = (f"int i = 10;\nint total = 0;\ndo {{\n    total += i;\n"
                    f"    i += {n};\n}} while (i < 10);\n"
                    "System.out.println(total);")
            val = 10
            why = ("A `do-while` always executes its body **at least once** before "
                   "testing, so total becomes 10 even though the condition `i < 10` was "
                   "already false at the start.")
            pool = [0, 10 + n, n]
        ch = [val] + numeric_distractors(val, rng, 3, pool)
        p = mcq(T, MEDIUM, "While-loop tracing", "What is printed?", ch, val, why,
                code=code, lang="java", tags=["loops", "while"])
        if p:
            out.append(p)


def f_offbyone(rng, out):
    variants = [
        ("for (int i = 0; i <= arr.length; i++) { sum += arr[i]; }",
         "It throws ArrayIndexOutOfBoundsException",
         "The condition should be `i < arr.length`. With `<=`, the final iteration reads "
         "`arr[arr.length]`, one past the last valid index.",
         ["It sums the array correctly", "It skips the last element",
          "It does not compile", "It sums all but the first element"]),
        ("for (int i = 1; i < arr.length; i++) { sum += arr[i]; }",
         "It skips the first element",
         "Starting at 1 omits `arr[0]`. Valid, but it computes the wrong total unless "
         "the loop is deliberately seeded with arr[0] beforehand.",
         ["It sums the array correctly", "It throws an exception",
          "It skips the last element", "It sums nothing"]),
        ("for (int i = 0; i < arr.length - 1; i++) { sum += arr[i]; }",
         "It skips the last element",
         "`arr.length - 1` as an exclusive bound stops at index length - 2. This bound "
         "is correct only when the body also touches `arr[i + 1]`.",
         ["It sums the array correctly", "It throws an exception",
          "It skips the first element", "It does not compile"]),
        ("for (int i = 0; i < arr.length; i++) { arr[i] = arr[i + 1]; }",
         "It throws ArrayIndexOutOfBoundsException",
         "On the last iteration `i + 1` equals `arr.length`. A shift loop must stop at "
         "`i < arr.length - 1`.",
         ["It shifts every element left", "It reverses the array",
          "It does not compile", "It leaves the array unchanged"]),
        ("int i = 0; while (i < arr.length) { sum += arr[i]; }",
         "It loops forever",
         "`i` is never incremented, so the condition stays true and the same element is "
         "added endlessly.",
         ["It sums the array correctly", "It throws an exception",
          "It executes exactly once", "It does not compile"]),
        ("for (int i = arr.length - 1; i >= 0; i--) { sum += arr[i]; }",
         "It sums the array correctly",
         "Counting down from `length - 1` to 0 inclusive visits every index exactly once. "
         "Addition is commutative, so the order doesn't change the total.",
         ["It skips the first element", "It throws an exception",
          "It skips the last element", "It loops forever"]),
        ("for (int i = arr.length; i > 0; i--) { sum += arr[i]; }",
         "It throws ArrayIndexOutOfBoundsException",
         "The very first read is `arr[arr.length]`. A downward loop must start at "
         "`arr.length - 1`.",
         ["It sums the array correctly", "It skips the last element",
          "It does not compile", "It loops forever"]),
        ("for (int i = 0; i < arr.length; i--) { sum += arr[i]; }",
         "It throws ArrayIndexOutOfBoundsException",
         "`i--` moves away from the bound, so i goes 0, -1, -2 ... and `arr[-1]` is out "
         "of bounds immediately on the second pass.",
         ["It loops forever", "It sums the array correctly",
          "It executes exactly once", "It does not compile"]),
    ]
    for code, val, why, pool in variants:
        for rep in range(3):
            full = ("int[] arr = {4, 8, 15, 16, 23};\nint sum = 0;\n" + code +
                    "\nSystem.out.println(sum);")
            prompts = ["What happens when this code runs?",
                       "Which statement best describes the behavior of this loop?",
                       "Select the correct description of what this code does."]
            p = mcq(T, MEDIUM, "Off-by-one errors", prompts[rep],
                    [val] + pool[:3], val, why, code=full, lang="java",
                    tags=["loops", "bugs", "off-by-one"])
            if p:
                out.append(p)


def f_loop_output(rng, out):
    for _ in range(40):
        kind = rng.choice(["fizz", "stars", "seq", "break_at"])
        if kind == "fizz":
            n = rng.randint(6, 16)
            parts = []
            for i in range(1, n + 1):
                if i % 15 == 0:
                    parts.append("FizzBuzz")
                elif i % 3 == 0:
                    parts.append("Fizz")
                elif i % 5 == 0:
                    parts.append("Buzz")
                else:
                    parts.append(str(i))
            val = " ".join(parts)
            code = (f"for (int i = 1; i <= {n}; i++) {{\n"
                    "    if (i % 15 == 0) System.out.print(\"FizzBuzz \");\n"
                    "    else if (i % 3 == 0) System.out.print(\"Fizz \");\n"
                    "    else if (i % 5 == 0) System.out.print(\"Buzz \");\n"
                    "    else System.out.print(i + \" \");\n}")
            why = ("Order matters: the `% 15` test must come first, or multiples of 15 "
                   f"would match `% 3` and print \"Fizz\". Output: {val}")
            bad = []
            for i in range(1, n + 1):
                if i % 3 == 0:
                    bad.append("Fizz")
                elif i % 5 == 0:
                    bad.append("Buzz")
                else:
                    bad.append(str(i))
            pool = [" ".join(bad), " ".join(str(i) for i in range(1, n + 1)),
                    " ".join(parts[:-1])]
        elif kind == "stars":
            n = rng.randint(3, 5)
            val = "|".join("*" * (i + 1) for i in range(n))
            code = (f"for (int i = 0; i < {n}; i++) {{\n"
                    "    for (int j = 0; j <= i; j++) {\n"
                    "        System.out.print(\"*\");\n    }\n"
                    "    System.out.print(\"|\");\n}")
            val = "".join("*" * (i + 1) + "|" for i in range(n))
            why = (f"Row i prints i + 1 stars then a bar, giving rows of 1, 2, ..., {n} "
                   f"stars.")
            pool = ["".join("*" * (n - i) + "|" for i in range(n)),
                    "*" * n, "".join("*" * i + "|" for i in range(n))]
        elif kind == "seq":
            a = rng.randint(1, 5)
            r = rng.randint(2, 3)
            k = rng.randint(4, 6)
            seq = [a * (r ** i) for i in range(k)]
            val = " ".join(str(x) for x in seq)
            code = (f"int v = {a};\nfor (int i = 0; i < {k}; i++) {{\n"
                    f"    System.out.print(v + \" \");\n    v *= {r};\n}}")
            why = (f"v starts at {a} and is multiplied by {r} **after** each print, "
                   f"so the printed values are {val}.")
            pool = [" ".join(str(a * (r ** i)) for i in range(1, k + 1)),
                    " ".join(str(a + r * i) for i in range(k)),
                    " ".join(str(x) for x in seq[::-1])]
        else:
            n = rng.randint(8, 15)
            stop = rng.randint(3, 6)
            printed = []
            for i in range(1, n + 1):
                if i == stop:
                    break
                printed.append(str(i))
            val = " ".join(printed)
            code = (f"for (int i = 1; i <= {n}; i++) {{\n"
                    f"    if (i == {stop}) break;\n"
                    "    System.out.print(i + \" \");\n}")
            why = (f"`break` exits the loop entirely as soon as i reaches {stop}, and "
                   f"it does so **before** the print, so {stop} is never shown.")
            pool = [" ".join(str(i) for i in range(1, stop + 1)),
                    " ".join(str(i) for i in range(1, n + 1)),
                    " ".join(str(i) for i in range(1, n + 1) if i != stop)]
        p = mcq(T, MEDIUM, "Loop output", "What is printed?",
                [val] + str_distractors(val, rng, pool, 3), val, why,
                code=code, lang="java", tags=["loops", "output"])
        if p:
            out.append(p)


def f_loop_frq(rng, out):
    specs = [
        ("Multiplication table", EASY,
         "Write a Java method `printTable(int n)` that prints an n x n multiplication "
         "table, with each row on its own line and values separated by a space.",
         "public static void printTable(int n) {\n"
         "    for (int i = 1; i <= n; i++) {\n"
         "        for (int j = 1; j <= n; j++) {\n"
         "            System.out.print(i * j + \" \");\n        }\n"
         "        System.out.println();\n    }\n}", "java",
         "The outer loop owns rows, the inner loop owns columns, and the `println()` "
         "after the inner loop is what ends each row.", ["loops", "nested"]),
        ("Sum of a digit string", MEDIUM,
         "Write a Python function `digit_sum(text)` that returns the sum of every digit "
         "character in `text`, ignoring all non-digits.",
         "def digit_sum(text):\n    total = 0\n"
         "    for ch in text:\n"
         "        if ch.isdigit():\n            total += int(ch)\n    return total",
         "python",
         "`isdigit()` filters, `int(ch)` converts a single character to its numeric value. "
         "Adding `ch` directly would concatenate or raise a TypeError.", ["loops", "strings"]),
        ("Triangle of stars", MEDIUM,
         "Write a Java method `triangle(int n)` printing n lines, where line i contains i "
         "asterisks (1-indexed).",
         "public static void triangle(int n) {\n"
         "    for (int i = 1; i <= n; i++) {\n"
         "        for (int j = 0; j < i; j++) {\n"
         "            System.out.print(\"*\");\n        }\n"
         "        System.out.println();\n    }\n}", "java",
         "The inner bound depends on the outer variable — that dependency is what makes "
         "the shape a triangle rather than a rectangle. Total stars: n(n+1)/2.",
         ["loops", "nested"]),
        ("Collatz length", HARD,
         "Write a Python function `collatz_length(n)` returning how many steps it takes "
         "to reach 1: halve n when even, otherwise 3n + 1.",
         "def collatz_length(n):\n    steps = 0\n"
         "    while n != 1:\n"
         "        n = n // 2 if n % 2 == 0 else 3 * n + 1\n        steps += 1\n"
         "    return steps", "python",
         "A while loop is right here because the number of iterations isn't known in "
         "advance. `n // 2` (not `/`) keeps n an integer.", ["loops", "while"]),
        ("Longest run", HARD,
         "Write a Python function `longest_run(nums)` returning the length of the longest "
         "run of consecutive equal values. Return 0 for an empty list.",
         "def longest_run(nums):\n    if not nums:\n        return 0\n"
         "    best = 1\n    current = 1\n"
         "    for i in range(1, len(nums)):\n"
         "        if nums[i] == nums[i - 1]:\n            current += 1\n"
         "        else:\n            current = 1\n"
         "        if current > best:\n            best = current\n    return best",
         "python",
         "Two counters: `current` resets on every change, `best` never decreases. Updating "
         "`best` inside the loop (not only in the else branch) is what handles a run that "
         "extends to the final element.", ["loops", "lists"]),
        ("Sum until threshold", MEDIUM,
         "Write a Java method `countUntil(int[] arr, int limit)` that adds elements from "
         "the front of `arr` until the running total would exceed `limit`, and returns "
         "how many elements were added.",
         "public static int countUntil(int[] arr, int limit) {\n"
         "    int total = 0;\n    int count = 0;\n"
         "    for (int v : arr) {\n"
         "        if (total + v > limit) {\n            break;\n        }\n"
         "        total += v;\n        count++;\n    }\n    return count;\n}", "java",
         "Test the *prospective* total before committing to it — checking after the fact "
         "would overshoot by one element.", ["loops", "arrays"]),
    ]
    for title, diff, prompt, sol, lang, expl, tags in specs:
        p = frq(T, diff, title, prompt, sol, lang, expl, tags=tags)
        if p:
            out.append(p)


FAMILIES = [f_iteration_count, f_while_traces, f_offbyone, f_loop_output, f_loop_frq]


def generate(rng):
    out = []
    for fam in FAMILIES:
        fam(rng, out)
    return out
