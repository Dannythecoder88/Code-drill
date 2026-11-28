"""Python problem families."""

from gen_core import mcq, frq, numeric_distractors, str_distractors, EASY, MEDIUM, HARD

T = "Python"


def f_slicing(rng, out):
    bases = ["abcdefgh", "programming", "recursion", "algorithm", "python3x",
             "variables", "iterate"]
    for _ in range(50):
        s = rng.choice(bases)
        kind = rng.choice(["basic", "neg", "step", "reverse", "openend"])
        if kind == "basic":
            i = rng.randint(0, len(s) - 3)
            j = rng.randint(i + 1, len(s))
            expr = f"s[{i}:{j}]"
            val = s[i:j]
            why = (f"Slices are half-open: start {i} is included, stop {j} is excluded, "
                   f"giving \"{val}\".")
            pool = [s[i:j + 1], s[i + 1:j], s[i:j - 1]]
        elif kind == "neg":
            i = rng.randint(2, 5)
            expr = f"s[-{i}:]"
            val = s[-i:]
            why = (f"A negative index counts from the end, so -{i} is the {i}th character "
                   f"from the right; the slice runs to the end: \"{val}\".")
            pool = [s[:-i], s[-i - 1:], s[i:]]
        elif kind == "step":
            st = rng.choice([2, 3])
            expr = f"s[::{st}]"
            val = s[::st]
            why = (f"A step of {st} keeps every {st}th character starting at index 0: "
                   f"\"{val}\".")
            pool = [s[1::st], s[::st + 1], s[::-st]]
        elif kind == "reverse":
            expr = "s[::-1]"
            val = s[::-1]
            why = "A step of -1 walks the string backwards, producing the reversal."
            pool = [s, s[1:] + s[0], s[::-2]]
        else:
            i = rng.randint(1, 4)
            expr = f"s[:{-i}]"
            val = s[:-i]
            why = (f"`s[:-{i}]` takes everything **except** the last {i} character(s): "
                   f"\"{val}\".")
            pool = [s[-i:], s[:i], s[:-i - 1]]
        code = f's = "{s}"\nprint({expr})'
        p = mcq(T, EASY, "String slicing", "What is printed?",
                [val] + str_distractors(val, rng, pool + [s, s[::-1]], 3),
                val, why, code=code, lang="python", tags=["strings", "slicing"])
        if p:
            out.append(p)


def f_py_division(rng, out):
    for _ in range(34):
        a = rng.randint(7, 90)
        b = rng.randint(2, 9)
        kind = rng.choice(["true", "floor", "mod", "negfloor"])
        if kind == "true":
            expr = f"{a} / {b}"
            val = repr(a / b)
            why = (f"In Python 3, `/` is **true division** and always yields a float, "
                   f"even when the result is whole.")
            pool = [str(a // b), f"{a // b}.0", repr(a % b)]
        elif kind == "floor":
            expr = f"{a} // {b}"
            val = str(a // b)
            why = f"`//` is floor division, discarding the fractional part: {a // b}."
            pool = [repr(a / b), str(a % b), str(a // b + 1)]
        elif kind == "mod":
            expr = f"{a} % {b}"
            val = str(a % b)
            why = f"`%` gives the remainder of {a} divided by {b}, which is {a % b}."
            pool = [str(a // b), str(b % a), str(a % b + 1)]
        else:
            expr = f"-{a} // {b}"
            val = str(-a // b)
            why = (f"Python's `//` **floors** (rounds toward negative infinity), so "
                   f"-{a} // {b} = {-a // b}, not {-(a // b)} the way truncation in "
                   f"Java or C would give.")
            pool = [str(-(a // b)), str(-a // b + 1), str(a // b)]
        code = f"print({expr})"
        p = mcq(T, EASY, "Division operators", "What is printed?",
                [val] + str_distractors(val, rng, pool, 3), val, why,
                code=code, lang="python", tags=["operators"])
        if p:
            out.append(p)


def f_range_loops(rng, out):
    for _ in range(46):
        kind = rng.choice(["list_range", "count", "sum_step", "reverse_range"])
        if kind == "list_range":
            a = rng.randint(0, 5)
            b = rng.randint(a + 3, a + 9)
            st = rng.choice([1, 2, 3])
            val = str(list(range(a, b, st)))
            code = f"print(list(range({a}, {b}, {st})))"
            why = (f"`range(start, stop, step)` starts at {a}, steps by {st}, and stops "
                   f"**before** {b}.")
            pool = [str(list(range(a, b + 1, st))), str(list(range(a + 1, b, st))),
                    str(list(range(a, b))), str(list(range(b, a, -st)))]
        elif kind == "count":
            n = rng.randint(6, 20)
            m = rng.randint(2, 5)
            c = len([i for i in range(n) if i % m == 0])
            val = str(c)
            code = (f"count = 0\nfor i in range({n}):\n"
                    f"    if i % {m} == 0:\n        count += 1\nprint(count)")
            why = (f"range({n}) yields 0..{n - 1}; the multiples of {m} in that span are "
                   f"{[i for i in range(n) if i % m == 0]} — {c} of them (0 counts, since "
                   f"0 % {m} == 0).")
            pool = [c - 1, c + 1, n // m]
            p = mcq(T, EASY, "Counting with range", "What is printed?",
                    [c] + numeric_distractors(c, rng, 3, pool), c, why,
                    code=code, lang="python", tags=["loops", "range"])
            if p:
                out.append(p)
            continue
        elif kind == "sum_step":
            n = rng.randint(5, 15)
            st = rng.choice([2, 3])
            tot = sum(range(0, n, st))
            code = (f"total = 0\nfor i in range(0, {n}, {st}):\n"
                    f"    total += i\nprint(total)")
            why = (f"i takes the values {list(range(0, n, st))}, summing to {tot}.")
            pool = [sum(range(n)), tot + n, tot - st]
            p = mcq(T, EASY, "Accumulating with range", "What is printed?",
                    [tot] + numeric_distractors(tot, rng, 3, pool), tot, why,
                    code=code, lang="python", tags=["loops", "range"])
            if p:
                out.append(p)
            continue
        else:
            n = rng.randint(4, 9)
            val = str(list(range(n, 0, -1)))
            code = f"print(list(range({n}, 0, -1)))"
            why = (f"A negative step counts down from {n}, stopping before 0, so 0 is "
                   f"**not** included.")
            pool = [str(list(range(n, -1, -1))), str(list(range(n - 1, 0, -1))),
                    str(list(range(1, n + 1)))]
        p = mcq(T, EASY, "range() semantics", "What is printed?",
                [val] + str_distractors(val, rng, pool, 3), val, why,
                code=code, lang="python", tags=["range"])
        if p:
            out.append(p)


def f_list_methods(rng, out):
    for _ in range(44):
        n = rng.randint(4, 6)
        vals = [rng.randint(1, 20) for _ in range(n)]
        lst = list(vals)
        lines = [f"nums = {vals}"]
        for _ in range(rng.randint(2, 3)):
            op = rng.choice(["append", "insert", "pop", "remove", "sort", "reverse",
                             "extend"])
            if op == "append":
                v = rng.randint(1, 20)
                lines.append(f"nums.append({v})")
                lst.append(v)
            elif op == "insert":
                i = rng.randrange(len(lst) + 1)
                v = rng.randint(1, 20)
                lines.append(f"nums.insert({i}, {v})")
                lst.insert(i, v)
            elif op == "pop" and len(lst) > 2:
                i = rng.randrange(len(lst))
                lines.append(f"nums.pop({i})")
                lst.pop(i)
            elif op == "remove":
                v = rng.choice(lst)
                lines.append(f"nums.remove({v})")
                lst.remove(v)
            elif op == "sort":
                lines.append("nums.sort()")
                lst.sort()
            elif op == "extend":
                ex = [rng.randint(1, 20) for _ in range(2)]
                lines.append(f"nums.extend({ex})")
                lst.extend(ex)
            else:
                lines.append("nums.reverse()")
                lst.reverse()
        lines.append("print(nums)")
        val = str(lst)
        pool = [str(vals), str(sorted(lst)), str(lst[::-1])]
        for _ in range(4):
            alt = list(lst)
            rng.shuffle(alt)
            pool.append(str(alt))
        why = ("Apply each call in order. `remove(v)` deletes the first element *equal to* "
               "v; `pop(i)` deletes by **index**; `sort()` and `reverse()` mutate in place "
               f"and return None. Final list: {val}.")
        p = mcq(T, MEDIUM, "List methods", "What is printed?",
                [val] + str_distractors(val, rng, pool, 3), val, why,
                code="\n".join(lines), lang="python", tags=["lists"])
        if p:
            out.append(p)


def f_aliasing(rng, out):
    for _ in range(24):
        kind = rng.choice(["alias", "copy", "nested", "default_arg"])
        if kind == "alias":
            v = rng.randint(1, 9)
            code = (f"a = [1, 2, 3]\nb = a\nb.append({v})\nprint(a)")
            val = str([1, 2, 3, v])
            why = ("`b = a` binds a second name to the **same list object**, so appending "
                   "through b is visible through a.")
            pool = [str([1, 2, 3]), str([v, 1, 2, 3]), str([1, 2, 3, v, v])]
        elif kind == "copy":
            v = rng.randint(1, 9)
            code = (f"a = [1, 2, 3]\nb = a[:]\nb.append({v})\nprint(a)")
            val = str([1, 2, 3])
            why = ("`a[:]` makes a shallow **copy**, so b is a different object and "
                   "appending to it leaves a untouched.")
            pool = [str([1, 2, 3, v]), str([v]), "None"]
        elif kind == "nested":
            code = ("grid = [[0] * 3] * 2\ngrid[0][0] = 9\nprint(grid)")
            val = str([[9, 0, 0], [9, 0, 0]])
            why = ("`[[0] * 3] * 2` repeats the **same inner list reference** twice, so "
                   "writing through one row changes both. Use "
                   "`[[0] * 3 for _ in range(2)]` instead.")
            pool = [str([[9, 0, 0], [0, 0, 0]]), str([[0, 0, 0], [0, 0, 0]]),
                    str([[9, 9, 9], [9, 9, 9]])]
        else:
            code = ("def add(item, bucket=[]):\n    bucket.append(item)\n    return bucket\n\n"
                    "print(add(1))\nprint(add(2))")
            val = "[1]\n[1, 2]"
            why = ("A mutable default argument is created **once**, when the function is "
                   "defined, and persists across calls. The idiom is `bucket=None` plus "
                   "`if bucket is None: bucket = []`.")
            pool = ["[1]\n[2]", "[1]\n[1]", "[1, 2]\n[1, 2]"]
        p = mcq(T, MEDIUM, "References and aliasing", "What is printed?",
                [val] + str_distractors(val, rng, pool, 3), val, why,
                code=code, lang="python", tags=["references", "mutability"])
        if p:
            out.append(p)


def f_comprehensions(rng, out):
    for _ in range(40):
        n = rng.randint(5, 11)
        kind = rng.choice(["square_filter", "nested", "cond_expr", "zip_pairs",
                           "dict_comp"])
        if kind == "square_filter":
            m = rng.choice([2, 3])
            val = str([i * i for i in range(n) if i % m == 0])
            code = f"print([i * i for i in range({n}) if i % {m} == 0])"
            why = (f"Filter first (multiples of {m} in 0..{n - 1}), then square each: "
                   f"{val}.")
            pool = [str([i * i for i in range(n)]),
                    str([i for i in range(n) if i % m == 0]),
                    str([i * i for i in range(1, n) if i % m == 0])]
        elif kind == "nested":
            a = rng.randint(2, 3)
            b = rng.randint(2, 3)
            val = str([(i, j) for i in range(a) for j in range(b)])
            code = f"print([(i, j) for i in range({a}) for j in range({b})])"
            why = ("Nested comprehension clauses read left to right like nested for-loops: "
                   "the **rightmost** varies fastest.")
            pool = [str([(j, i) for i in range(a) for j in range(b)]),
                    str([(i, j) for j in range(b) for i in range(a)]),
                    str(list(zip(range(a), range(b))))]
        elif kind == "cond_expr":
            k = rng.randint(3, 6)
            val = str(["hi" if i < k else "lo" for i in range(n)])
            code = f'print(["hi" if i < {k} else "lo" for i in range({n})])'
            why = (f"The conditional *expression* picks a value per element (it is not a "
                   f"filter), so the result always has {n} entries.")
            pool = [str(["hi" for i in range(n) if i < k]),
                    str(["lo" if i < k else "hi" for i in range(n)]),
                    str(["hi" if i <= k else "lo" for i in range(n)])]
        elif kind == "zip_pairs":
            xs = [rng.randint(1, 9) for _ in range(3)]
            ys = [rng.randint(1, 9) for _ in range(4)]
            val = str([x * y for x, y in zip(xs, ys)])
            code = f"xs = {xs}\nys = {ys}\nprint([x * y for x, y in zip(xs, ys)])"
            why = (f"`zip` stops at the **shorter** sequence, so only {len(xs)} pairs are "
                   f"produced and the last element of ys is ignored.")
            pool = [str([x * y for x, y in zip(xs, ys)] + [ys[-1]]),
                    str(xs + ys), str([x + y for x, y in zip(xs, ys)])]
        else:
            words = ["ant", "bee", "crab", "dog"]
            val = str({w: len(w) for w in words})
            code = f"words = {words}\nprint({{w: len(w) for w in words}})"
            why = "A dict comprehension maps each word to its length, preserving insertion order."
            pool = [str({len(w): w for w in words}), str([len(w) for w in words]),
                    str(set(words))]
        p = mcq(T, MEDIUM, "Comprehensions", "What is printed?",
                [val] + str_distractors(val, rng, pool, 3), val, why,
                code=code, lang="python", tags=["comprehensions"])
        if p:
            out.append(p)


def f_dicts(rng, out):
    for _ in range(30):
        kind = rng.choice(["get", "count", "update", "keys_order", "setdefault"])
        if kind == "get":
            d = {"a": rng.randint(1, 9), "b": rng.randint(1, 9)}
            dflt = rng.randint(10, 20)
            code = f"d = {d}\nprint(d.get('z', {dflt}))"
            val = str(dflt)
            why = ("`get` returns the default instead of raising `KeyError` when the key "
                   "is missing.")
            pool = ["None", "KeyError", str(d['a'])]
        elif kind == "count":
            s = rng.choice(["banana", "mississippi", "bookkeeper", "assesses"])
            counts = {}
            for ch in s:
                counts[ch] = counts.get(ch, 0) + 1
            code = (f's = "{s}"\ncounts = {{}}\nfor ch in s:\n'
                    f"    counts[ch] = counts.get(ch, 0) + 1\nprint(counts)")
            val = str(counts)
            why = (f"The classic frequency-count idiom. Keys appear in **first-seen** "
                   f"order in Python 3.7+.")
            alt = dict(sorted(counts.items()))
            pool = [str(alt), str(list(counts.values())), str(set(s))]
        elif kind == "update":
            d1 = {"x": 1, "y": 2}
            d2 = {"y": rng.randint(5, 9), "z": rng.randint(5, 9)}
            merged = dict(d1)
            merged.update(d2)
            code = f"d = {d1}\nd.update({d2})\nprint(d)"
            val = str(merged)
            why = ("`update` overwrites existing keys with the new values and appends "
                   "genuinely new keys at the end.")
            pool = [str({**d2, **d1}), str(d1), str(d2)]
        elif kind == "keys_order":
            code = ("d = {}\nd['c'] = 1\nd['a'] = 2\nd['b'] = 3\nprint(list(d))")
            val = str(['c', 'a', 'b'])
            why = ("Since Python 3.7 dicts preserve **insertion** order, not sorted order. "
                   "`list(d)` gives the keys.")
            pool = [str(['a', 'b', 'c']), str([1, 2, 3]), str(['b', 'a', 'c'])]
        else:
            code = ("d = {'a': [1]}\nd.setdefault('a', []).append(2)\n"
                    "d.setdefault('b', []).append(3)\nprint(d)")
            val = str({'a': [1, 2], 'b': [3]})
            why = ("`setdefault` returns the existing value if the key is present, "
                   "otherwise inserts the default and returns it — so both appends land "
                   "on the right list.")
            pool = [str({'a': [2], 'b': [3]}), str({'a': [1], 'b': [3]}),
                    str({'a': [1, 2]})]
        p = mcq(T, MEDIUM, "Dictionaries", "What is printed?",
                [val] + str_distractors(val, rng, pool, 3), val, why,
                code=code, lang="python", tags=["dicts"])
        if p:
            out.append(p)


def f_py_hard(rng, out):
    items = [
        ("Closures in a loop",
         "fs = []\nfor i in range(3):\n    fs.append(lambda: i)\nprint([f() for f in fs])",
         "[2, 2, 2]",
         "Each lambda closes over the **variable** `i`, not its value at creation time. "
         "By the time they're called the loop has finished and `i` is 2. Fix it with a "
         "default argument: `lambda i=i: i`.",
         ["[0, 1, 2]", "[0, 0, 0]", "[1, 1, 1]", "[3, 3, 3]"]),
        ("Generator laziness",
         "g = (x * 2 for x in [1, 2, 3])\nprint(sum(g))\nprint(sum(g))",
         "12\n0",
         "A generator is exhausted after one full pass. The second `sum` sees an empty "
         "iterator and returns 0.",
         ["12\n12", "6\n6", "12\nNone", "0\n12"]),
        ("Tuple immutability with a mutable member",
         "t = (1, [2, 3])\nt[1].append(4)\nprint(t)",
         "(1, [2, 3, 4])",
         "The tuple is immutable in that you can't rebind its slots — but slot 1 holds a "
         "reference to a list, and that list is still mutable.",
         ["TypeError", "(1, [2, 3])", "(1, [2, 3], 4)", "(1, 4)"]),
        ("Truthiness and `or`",
         "print(0 or [] or 'x' or 5)",
         "x",
         "`or` returns the **first truthy operand** (not a boolean). 0 and [] are falsy, "
         "so it returns 'x' and never evaluates 5.",
         ["True", "5", "0", "False"]),
        ("Chained comparison",
         "print(3 > 2 > 1)\nprint((3 > 2) > 1)",
         "True\nFalse",
         "Python chains comparisons: `3 > 2 > 1` means `3 > 2 and 2 > 1`. Forcing the "
         "grouping makes the left side `True`, and `True > 1` is `1 > 1` — False.",
         ["True\nTrue", "False\nFalse", "True\nNone", "False\nTrue"]),
        ("is versus ==",
         "a = [1, 2]\nb = [1, 2]\nprint(a == b, a is b)",
         "True False",
         "`==` compares contents; `is` compares identity. Two separately-built lists are "
         "equal but not the same object.",
         ["True True", "False False", "False True", "None None"]),
        ("Sorting stability",
         "data = [('b', 2), ('a', 2), ('c', 1)]\n"
         "print(sorted(data, key=lambda p: p[1]))",
         "[('c', 1), ('b', 2), ('a', 2)]",
         "Python's sort is **stable**: items with equal keys keep their original relative "
         "order, so ('b', 2) still precedes ('a', 2).",
         ["[('c', 1), ('a', 2), ('b', 2)]", "[('a', 2), ('b', 2), ('c', 1)]",
          "[('b', 2), ('a', 2), ('c', 1)]", "[('c', 1), ('b', 2)]"]),
        ("Mutating a list while iterating",
         "nums = [1, 2, 3, 4]\nfor n in nums:\n    if n % 2 == 0:\n        nums.remove(n)\n"
         "print(nums)",
         "[1, 3]",
         "Removing during iteration shifts elements left while the internal index keeps "
         "advancing. Here it happens to look right, but with consecutive evens "
         "(e.g. [1, 2, 4, 5]) it silently skips one. Iterate over a copy: `for n in nums[:]`.",
         ["[1, 2, 3, 4]", "[1, 3, 4]", "[]", "RuntimeError"]),
        ("Set operations",
         "a = {1, 2, 3, 4}\nb = {3, 4, 5}\nprint(sorted(a - b), sorted(a & b))",
         "[1, 2] [3, 4]",
         "`-` is set difference (in a but not b); `&` is intersection (in both).",
         ["[3, 4] [1, 2]", "[1, 2, 5] [3, 4]", "[1, 2] [1, 2, 3, 4, 5]",
          "[5] [3, 4]"]),
        ("String immutability",
         's = "abc"\nt = s\ns += "d"\nprint(s, t)',
         "abcd abc",
         "Strings are immutable, so `s += \"d\"` **rebinds** s to a brand-new string. "
         "`t` still refers to the original.",
         ["abcd abcd", "abc abc", "abc abcd", "TypeError"]),
        ("Slice assignment",
         "nums = [1, 2, 3, 4, 5]\nnums[1:4] = [9]\nprint(nums)",
         "[1, 9, 5]",
         "Assigning to a slice replaces that whole span, and the replacement need not be "
         "the same length — three elements are removed and one is spliced in.",
         ["[1, 9, 4, 5]", "[1, 9, 3, 4, 5]", "[9]", "TypeError"]),
        ("Shallow copy of nested lists",
         "import copy\ngrid = [[1, 2], [3, 4]]\nshallow = copy.copy(grid)\n"
         "shallow[0][0] = 99\nprint(grid)",
         "[[99, 2], [3, 4]]",
         "A shallow copy duplicates the outer list only; the inner lists are shared. "
         "`copy.deepcopy` would be needed to isolate them.",
         ["[[1, 2], [3, 4]]", "[[99, 2], [99, 4]]", "[[1, 2], [99, 4]]", "TypeError"]),
    ]
    for title, code, val, why, pool in items:
        p = mcq(T, HARD, title, "What is printed?", [val] + pool[:3], val, why,
                code=code, lang="python", tags=["semantics", "gotchas"])
        if p:
            out.append(p)


def f_py_frq(rng, out):
    specs = [
        ("count_vowels", EASY,
         "Write `count_vowels(s)` returning the number of vowels in the lowercase "
         "string `s`.",
         "def count_vowels(s):\n    return sum(1 for ch in s if ch in 'aeiou')",
         "A generator expression inside `sum` counts without building an intermediate "
         "list. `ch in 'aeiou'` is a substring test that works per-character here.",
         ["strings"]),
        ("second_largest", MEDIUM,
         "Write `second_largest(nums)` returning the second-largest **distinct** value, "
         "or None if there aren't two distinct values.",
         "def second_largest(nums):\n    distinct = sorted(set(nums), reverse=True)\n"
         "    return distinct[1] if len(distinct) > 1 else None",
         "`set` removes duplicates so 'distinct' is handled for free. Sorting is O(n log n); "
         "a single pass tracking the top two would be O(n) if that matters.",
         ["lists"]),
        ("is_prime", MEDIUM,
         "Write `is_prime(n)` returning True if `n` is prime.",
         "def is_prime(n):\n    if n < 2:\n        return False\n"
         "    if n % 2 == 0:\n        return n == 2\n"
         "    i = 3\n    while i * i <= n:\n"
         "        if n % i == 0:\n            return False\n        i += 2\n"
         "    return True",
         "Only test divisors up to sqrt(n): if n = a*b then one factor is at most sqrt(n). "
         "Skipping even divisors halves the work again. O(sqrt n).",
         ["math", "loops"]),
        ("flatten", MEDIUM,
         "Write `flatten(grid)` that turns a list of lists into a single flat list, "
         "preserving order.",
         "def flatten(grid):\n    out = []\n    for row in grid:\n"
         "        for value in row:\n            out.append(value)\n    return out",
         "Two nested loops, or equivalently "
         "`[v for row in grid for v in row]` — note the clause order matches the loop "
         "nesting, outer first.",
         ["2D lists"]),
        ("word_frequencies", MEDIUM,
         "Write `word_frequencies(text)` returning a dict mapping each whitespace-"
         "separated word to how many times it appears.",
         "def word_frequencies(text):\n    counts = {}\n"
         "    for word in text.split():\n"
         "        counts[word] = counts.get(word, 0) + 1\n    return counts",
         "`split()` with no argument splits on runs of whitespace and drops empty strings. "
         "`get(word, 0)` avoids a KeyError on the first sighting.",
         ["dicts", "strings"]),
        ("binary_search", HARD,
         "Write `binary_search(sorted_nums, target)` returning the index of `target` "
         "or -1 if absent.",
         "def binary_search(sorted_nums, target):\n"
         "    lo, hi = 0, len(sorted_nums) - 1\n"
         "    while lo <= hi:\n        mid = (lo + hi) // 2\n"
         "        if sorted_nums[mid] == target:\n            return mid\n"
         "        elif sorted_nums[mid] < target:\n            lo = mid + 1\n"
         "        else:\n            hi = mid - 1\n    return -1",
         "The invariant is that the target, if present, lies in [lo, hi]. `lo <= hi` (not "
         "`<`) is required so single-element ranges get checked. O(log n).",
         ["searching"]),
        ("transpose", HARD,
         "Write `transpose(grid)` that returns the transpose of a rectangular 2D list "
         "(rows become columns).",
         "def transpose(grid):\n    if not grid:\n        return []\n"
         "    return [[grid[r][c] for r in range(len(grid))]\n"
         "            for c in range(len(grid[0]))]",
         "The output has `len(grid[0])` rows and `len(grid)` columns — the dimensions "
         "swap. `list(zip(*grid))` is the idiomatic one-liner, but yields tuples.",
         ["2D lists"]),
        ("fib_memo", HARD,
         "Write `fib(n)` computing the nth Fibonacci number efficiently using memoization.",
         "def fib(n, memo=None):\n    if memo is None:\n        memo = {}\n"
         "    if n < 2:\n        return n\n"
         "    if n in memo:\n        return memo[n]\n"
         "    memo[n] = fib(n - 1, memo) + fib(n - 2, memo)\n    return memo[n]",
         "Memoization collapses the naive O(2^n) call tree to O(n) by computing each "
         "subproblem once. Note `memo=None` rather than `memo={}` — a mutable default "
         "would leak state between top-level calls.",
         ["recursion", "dynamic programming"]),
        ("running_total", EASY,
         "Write `running_total(nums)` returning a list where element i is the sum of "
         "`nums[0..i]`.",
         "def running_total(nums):\n    out = []\n    total = 0\n"
         "    for n in nums:\n        total += n\n        out.append(total)\n    return out",
         "Keep one accumulator and append after each update. `itertools.accumulate` does "
         "the same thing in the standard library.",
         ["lists", "loops"]),
        ("most_common_char", MEDIUM,
         "Write `most_common_char(s)` returning the character that appears most often in "
         "`s`. On a tie, return whichever appears first in the string.",
         "def most_common_char(s):\n    counts = {}\n"
         "    for ch in s:\n        counts[ch] = counts.get(ch, 0) + 1\n"
         "    best = s[0]\n"
         "    for ch in s:\n"
         "        if counts[ch] > counts[best]:\n            best = ch\n    return best",
         "Counting first, then scanning the *original string* for the max, is what makes "
         "the tie-break 'first appearance' rather than arbitrary dict order.",
         ["dicts", "strings"]),
    ]
    for name, diff, prompt, sol, expl, tags in specs:
        p = frq(T, diff, name, prompt, sol, "python", expl, tags=tags)
        if p:
            out.append(p)


FAMILIES = [f_slicing, f_py_division, f_range_loops, f_list_methods, f_aliasing,
            f_comprehensions, f_dicts, f_py_hard, f_py_frq]


def generate(rng):
    out = []
    for fam in FAMILIES:
        fam(rng, out)
    return out
