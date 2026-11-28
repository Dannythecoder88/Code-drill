"""Java problem families (AP CSA style)."""

import random
from gen_core import mcq, frq, numeric_distractors, str_distractors, EASY, MEDIUM, HARD

T = "Java"


def jdiv(a, b):
    """Java integer division truncates toward zero, unlike Python's floor."""
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def jmod(a, b):
    return a - jdiv(a, b) * b


# --------------------------------------------------------------------------
# EASY
# --------------------------------------------------------------------------

def f_int_arithmetic(rng, out):
    for _ in range(46):
        a = rng.randint(7, 99)
        b = rng.randint(2, 9)
        c = rng.randint(2, 9)
        form = rng.choice(["div_then_mul", "mod_mix", "mixed_prec", "neg_div"])
        if form == "div_then_mul":
            expr = f"{a} / {b} * {c}"
            val = jdiv(a, b) * c
            why = (f"`/` and `*` have equal precedence and evaluate left to right. "
                   f"`{a} / {b}` is integer division = {jdiv(a, b)} (the fractional part is "
                   f"discarded), then {jdiv(a, b)} * {c} = {val}.")
            pool = [a * c // b, round(a / b) * c, a // (b * c)]
        elif form == "mod_mix":
            expr = f"{a} % {b} + {a} / {b}"
            val = jmod(a, b) + jdiv(a, b)
            why = (f"`{a} % {b}` = {jmod(a, b)} (remainder) and `{a} / {b}` = {jdiv(a, b)} "
                   f"(integer quotient). {jmod(a, b)} + {jdiv(a, b)} = {val}.")
            pool = [jmod(a, b) * jdiv(a, b), a % b, a // b]
        elif form == "mixed_prec":
            expr = f"{a} + {b} * {c} - {b}"
            val = a + b * c - b
            why = (f"`*` binds tighter than `+` and `-`: {b} * {c} = {b * c}, "
                   f"then {a} + {b * c} - {b} = {val}.")
            pool = [(a + b) * c - b, a + b * (c - b)]
        else:
            expr = f"-{a} / {b}"
            val = jdiv(-a, b)
            why = (f"Java integer division truncates **toward zero**, so -{a} / {b} = {val}, "
                   f"not {-a // b} (which is what flooring would give).")
            pool = [-a // b, -(a // b) - 1, 0]
        code = f"int result = {expr};\nSystem.out.println(result);"
        ch = [val] + numeric_distractors(val, rng, 3, pool)
        p = mcq(T, EASY, "Integer arithmetic",
                "What does the following Java code print?",
                ch, val, why, code=code, lang="java",
                tags=["operators", "int division"])
        if p:
            out.append(p)


def f_string_methods(rng, out):
    words = ["computer", "algorithm", "variable", "boolean", "iterator", "abstract",
             "package", "recursion", "compiler", "interface", "parameter", "constant"]
    for _ in range(46):
        w = rng.choice(words)
        kind = rng.choice(["substring2", "substring1", "indexOf", "length_sub", "concat"])
        if kind == "substring2":
            i = rng.randint(0, len(w) - 4)
            j = rng.randint(i + 2, len(w))
            expr = f'"{w}".substring({i}, {j})'
            val = w[i:j]
            why = (f"`substring(a, b)` returns characters from index a up to **but not "
                   f"including** b, so indices {i}..{j - 1} give \"{val}\".")
            pool = [w[i:j + 1], w[i + 1:j], w[i:j - 1], w[i - 1:j] if i else w[:j]]
        elif kind == "substring1":
            i = rng.randint(1, len(w) - 2)
            expr = f'"{w}".substring({i})'
            val = w[i:]
            why = f"The one-argument `substring(a)` runs from index {i} to the end: \"{val}\"."
            pool = [w[:i], w[i + 1:], w[i - 1:]]
        elif kind == "indexOf":
            ch = rng.choice(list(set(w)))
            expr = f'"{w}".indexOf("{ch}")'
            val = w.index(ch)
            why = (f"`indexOf` returns the index of the **first** occurrence, counting from 0. "
                   f"'{ch}' first appears at index {val}.")
            pool = [val + 1, w.rindex(ch), -1]
        elif kind == "length_sub":
            i = rng.randint(1, 3)
            expr = f'"{w}".substring({i}).length()'
            val = len(w) - i
            why = (f"\"{w}\" has length {len(w)}; dropping the first {i} character(s) "
                   f"leaves {val}.")
            pool = [len(w), len(w) - i - 1, i]
        else:
            other = rng.choice([x for x in words if x != w])[:3]
            expr = f'"{w[:4]}" + "{other}"'
            val = w[:4] + other
            why = "`+` on two Strings concatenates them left to right."
            pool = [other + w[:4], w[:4] + " " + other, w[:4]]
        code = f"System.out.println({expr});"
        vals = [val] + str_distractors(val, rng, [str(x) for x in pool] +
                                       [w, w[::-1], w.upper()], 3)
        p = mcq(T, EASY, "String methods", "What is printed?",
                vals, val, why, code=code, lang="java", tags=["String"])
        if p:
            out.append(p)


def f_incr_decr(rng, out):
    for _ in range(34):
        x = rng.randint(2, 15)
        form = rng.choice(["post", "pre", "compound"])
        if form == "post":
            code = (f"int x = {x};\nint y = x++;\n"
                    f"System.out.println(x + \" \" + y);")
            val = f"{x + 1} {x}"
            why = ("`x++` is *post*-increment: it yields the old value ({0}) to `y`, "
                   "then x becomes {1}.".format(x, x + 1))
            pool = [f"{x} {x + 1}", f"{x + 1} {x + 1}", f"{x} {x}"]
        elif form == "pre":
            code = (f"int x = {x};\nint y = ++x;\n"
                    f"System.out.println(x + \" \" + y);")
            val = f"{x + 1} {x + 1}"
            why = ("`++x` is *pre*-increment: x is raised to {0} first, and that new "
                   "value is assigned to y.".format(x + 1))
            pool = [f"{x + 1} {x}", f"{x} {x + 1}", f"{x} {x}"]
        else:
            k = rng.randint(2, 6)
            code = f"int x = {x};\nx *= {k};\nx -= {k};\nSystem.out.println(x);"
            val = str(x * k - k)
            why = (f"`x *= {k}` means `x = x * {k}` = {x * k}; then `x -= {k}` "
                   f"gives {x * k - k}.")
            pool = [str(x * k), str((x - k) * k), str(x * k + k)]
        p = mcq(T, EASY, "Increment and compound assignment", "What is printed?",
                [val] + pool, val, why, code=code, lang="java",
                tags=["operators"])
        if p:
            out.append(p)


def f_boolean_logic(rng, out):
    for _ in range(34):
        a = rng.randint(1, 20)
        b = rng.randint(1, 20)
        op1 = rng.choice(["<", ">", "<=", ">=", "==", "!="])
        op2 = rng.choice(["<", ">", "<=", ">="])
        joiner = rng.choice(["&&", "||"])
        c = rng.randint(1, 20)
        py = {"<": "<", ">": ">", "<=": "<=", ">=": ">=", "==": "==", "!=": "!="}
        left = eval(f"{a} {py[op1]} {b}")
        right = eval(f"{b} {py[op2]} {c}")
        val = (left and right) if joiner == "&&" else (left or right)
        code = (f"int a = {a}, b = {b}, c = {c};\n"
                f"System.out.println(a {op1} b {joiner} b {op2} c);")
        why = (f"`a {op1} b` is {str(left).lower()} and `b {op2} c` is {str(right).lower()}; "
               f"`{joiner}` gives {str(val).lower()}."
               + (" Note `&&` short-circuits, but both sides here are side-effect free."
                  if joiner == "&&" else ""))
        p = mcq(T, EASY, "Boolean expressions", "What is printed?",
                ["true", "false", "0", "1"], str(val).lower(), why,
                code=code, lang="java", tags=["boolean"])
        if p:
            out.append(p)


def f_casting(rng, out):
    for _ in range(30):
        kind = rng.choice(["d2i", "char", "intdouble"])
        if kind == "d2i":
            d = round(rng.uniform(1.1, 40.9), 1)
            code = f"double d = {d};\nint n = (int) d;\nSystem.out.println(n);"
            val = str(int(d))
            why = f"Casting a double to int **truncates** toward zero: {d} becomes {int(d)}."
            pool = [str(round(d)), str(int(d) + 1), str(d)]
        elif kind == "char":
            c = rng.choice("abcdefghijklmnopqrstuvw")
            k = rng.randint(1, 5)
            code = (f"char c = '{c}';\nchar next = (char)(c + {k});\n"
                    f"System.out.println(next);")
            val = chr(ord(c) + k)
            why = (f"A char promotes to its Unicode value ({ord(c)}) in arithmetic; "
                   f"{ord(c)} + {k} = {ord(c) + k}, cast back to char is '{val}'.")
            pool = [str(ord(c) + k), chr(ord(c) + k + 1), chr(ord(c) - k)]
        else:
            a = rng.randint(3, 20)
            b = rng.randint(2, 7)
            code = f"System.out.println({a} / {b} + 0.0);"
            val = f"{float(jdiv(a, b))}"
            why = (f"Both operands of `/` are ints, so integer division happens **first** "
                   f"({jdiv(a, b)}); adding 0.0 only then widens it to a double.")
            pool = [f"{a / b:.4f}", f"{round(a / b, 1)}", f"{jdiv(a, b)}"]
        p = mcq(T, EASY, "Casting and type promotion", "What is printed?",
                [val] + pool, val, why, code=code, lang="java",
                tags=["casting", "types"])
        if p:
            out.append(p)


# --------------------------------------------------------------------------
# MEDIUM
# --------------------------------------------------------------------------

def f_arraylist_ops(rng, out):
    for _ in range(46):
        n = rng.randint(4, 6)
        vals = [rng.randint(1, 30) for _ in range(n)]
        lst = list(vals)
        lines = [f"List<Integer> list = new ArrayList<Integer>();"]
        for v in vals:
            lines.append(f"list.add({v});")
        ops = rng.randint(2, 3)
        for _ in range(ops):
            op = rng.choice(["remove", "set", "addAt"])
            if op == "remove" and len(lst) > 2:
                i = rng.randrange(len(lst))
                lines.append(f"list.remove({i});")
                lst.pop(i)
            elif op == "set":
                i = rng.randrange(len(lst))
                v = rng.randint(1, 30)
                lines.append(f"list.set({i}, {v});")
                lst[i] = v
            else:
                i = rng.randrange(len(lst) + 1)
                v = rng.randint(1, 30)
                lines.append(f"list.add({i}, {v});")
                lst.insert(i, v)
        lines.append("System.out.println(list);")
        val = "[" + ", ".join(str(x) for x in lst) + "]"
        pool = []
        for _ in range(6):
            alt = list(lst)
            rng.shuffle(alt)
            pool.append("[" + ", ".join(str(x) for x in alt) + "]")
        pool.append("[" + ", ".join(str(x) for x in vals) + "]")
        # Only explain the operations this particular problem actually used.
        body = "\n".join(lines)
        notes = []
        if "list.remove(" in body:
            notes.append("`remove(int)` removes by **index** and shifts later "
                         "elements left")
        if "list.add(" in body and any(l.count(",") == 1 and l.startswith("list.add(")
                                       for l in lines):
            notes.append("`add(i, v)` inserts at i and shifts the rest right")
        if "list.set(" in body:
            notes.append("`set(i, v)` overwrites in place without changing the size")
        why = ("Track the list after each call. " + "; ".join(notes) +
               f". Final list: {val}.")
        p = mcq(T, MEDIUM, "ArrayList operations",
                "What does this code print?", [val] + pool[:3], val, why,
                code="\n".join(lines), lang="java", tags=["ArrayList", "collections"])
        if p:
            out.append(p)


def f_loop_trace_java(rng, out):
    for _ in range(50):
        kind = rng.choice(["accum", "nested", "whilecond", "skipper"])
        if kind == "accum":
            n = rng.randint(5, 14)
            step = rng.randint(2, 4)
            total = 0
            for i in range(0, n, step):
                total += i
            code = (f"int total = 0;\nfor (int i = 0; i < {n}; i += {step}) {{\n"
                    f"    total += i;\n}}\nSystem.out.println(total);")
            val = total
            why = (f"i takes the values {', '.join(str(i) for i in range(0, n, step))}; "
                   f"their sum is {total}.")
            pool = [total + n, sum(range(n)), total - step]
        elif kind == "nested":
            a = rng.randint(3, 6)
            b = rng.randint(3, 6)
            cnt = sum(1 for i in range(a) for j in range(i, b) if True)
            code = (f"int count = 0;\nfor (int i = 0; i < {a}; i++) {{\n"
                    f"    for (int j = i; j < {b}; j++) {{\n"
                    f"        count++;\n    }}\n}}\nSystem.out.println(count);")
            val = cnt
            why = (f"The inner loop runs max(0, {b} - i) times for each i. "
                   f"Summing over i = 0..{a - 1} gives "
                   f"{' + '.join(str(max(0, b - i)) for i in range(a))} = {cnt}.")
            pool = [a * b, cnt + a, a * b - a]
        elif kind == "whilecond":
            x = rng.randint(30, 90)
            d = rng.randint(2, 4)
            steps = 0
            v = x
            while v > 1:
                v = jdiv(v, d)
                steps += 1
            code = (f"int x = {x};\nint steps = 0;\nwhile (x > 1) {{\n"
                    f"    x = x / {d};\n    steps++;\n}}\n"
                    f"System.out.println(steps);")
            val = steps
            why = (f"Each pass divides x by {d} using integer division. "
                   f"Starting at {x} it takes {steps} passes to reach 1 or 0.")
            pool = [steps + 1, steps - 1, x // d]
        else:
            n = rng.randint(10, 20)
            m = rng.randint(2, 4)
            total = sum(i for i in range(1, n + 1) if i % m != 0)
            code = (f"int total = 0;\nfor (int i = 1; i <= {n}; i++) {{\n"
                    f"    if (i % {m} == 0) continue;\n    total += i;\n}}\n"
                    f"System.out.println(total);")
            val = total
            why = (f"`continue` skips multiples of {m}. Sum of 1..{n} is "
                   f"{n * (n + 1) // 2}; subtracting the multiples of {m} "
                   f"({sum(i for i in range(1, n + 1) if i % m == 0)}) leaves {total}.")
            pool = [n * (n + 1) // 2, sum(i for i in range(1, n + 1) if i % m == 0)]
        ch = [val] + numeric_distractors(val, rng, 3, pool)
        p = mcq(T, MEDIUM, "Loop tracing", "What is printed?", ch, val, why,
                code=code, lang="java", tags=["loops", "tracing"])
        if p:
            out.append(p)


def f_polymorphism(rng, out):
    pairs = [("Animal", "Dog", "speak", "Some sound", "Woof"),
             ("Shape", "Circle", "name", "shape", "circle"),
             ("Vehicle", "Car", "describe", "a vehicle", "a car"),
             ("Employee", "Manager", "role", "employee", "manager"),
             ("Plant", "Tree", "kind", "plant", "tree"),
             ("Bird", "Penguin", "move", "flies", "swims"),
             ("Account", "Savings", "label", "account", "savings"),
             ("Media", "Book", "kind", "media", "book")]
    for base, sub, meth, bmsg, smsg in pairs:
        for variant in range(4):
            if variant == 0:
                code = (f"class {base} {{\n"
                        f"    public String {meth}() {{ return \"{bmsg}\"; }}\n}}\n"
                        f"class {sub} extends {base} {{\n"
                        f"    public String {meth}() {{ return \"{smsg}\"; }}\n}}\n\n"
                        f"{base} a = new {sub}();\nSystem.out.println(a.{meth}());")
                val = smsg
                why = (f"The *declared* type is `{base}`, but the **object** is a `{sub}`. "
                       f"Java dispatches instance methods on the runtime type, so the "
                       f"override in `{sub}` runs.")
            elif variant == 1:
                code = (f"class {base} {{\n"
                        f"    public String {meth}() {{ return \"{bmsg}\"; }}\n}}\n"
                        f"class {sub} extends {base} {{\n"
                        f"    public String {meth}() {{ return super.{meth}() + \"/{smsg}\"; }}\n}}\n\n"
                        f"{base} a = new {sub}();\nSystem.out.println(a.{meth}());")
                val = f"{bmsg}/{smsg}"
                why = (f"`super.{meth}()` calls the superclass version first, returning "
                       f"\"{bmsg}\", which is then concatenated with \"/{smsg}\".")
            elif variant == 2:
                code = (f"class {base} {{\n"
                        f"    public String {meth}() {{ return \"{bmsg}\"; }}\n"
                        f"    public String show() {{ return \"[\" + {meth}() + \"]\"; }}\n}}\n"
                        f"class {sub} extends {base} {{\n"
                        f"    public String {meth}() {{ return \"{smsg}\"; }}\n}}\n\n"
                        f"System.out.println(new {sub}().show());")
                val = f"[{smsg}]"
                why = (f"`show()` is inherited from `{base}`, but the unqualified call to "
                       f"`{meth}()` inside it is still dynamically dispatched on the actual "
                       f"object — a `{sub}` — so the override runs.")
            else:
                code = (f"class {base} {{\n"
                        f"    public String {meth}() {{ return \"{bmsg}\"; }}\n}}\n"
                        f"class {sub} extends {base} {{ }}\n\n"
                        f"{base} a = new {sub}();\nSystem.out.println(a.{meth}());")
                val = bmsg
                why = (f"`{sub}` does **not** override `{meth}()`, so the inherited "
                       f"implementation from `{base}` runs.")
            pool = [bmsg, smsg, f"{smsg}/{bmsg}", f"[{bmsg}]",
                    "Compiler error", f"{bmsg}{smsg}"]
            p = mcq(T, MEDIUM, "Inheritance and polymorphism",
                    "What is printed?", [val] + str_distractors(val, rng, pool, 3),
                    val, why, code=code, lang="java",
                    tags=["inheritance", "polymorphism"])
            if p:
                out.append(p)


def f_equality(rng, out):
    for _ in range(24):
        kind = rng.choice(["new_string", "literal", "integer_cache", "wrapper"])
        if kind == "new_string":
            s = rng.choice(["hello", "apcsa", "java", "code", "exam"])
            code = (f'String a = "{s}";\nString b = new String("{s}");\n'
                    f'System.out.println((a == b) + " " + a.equals(b));')
            val = "false true"
            why = ("`new String(...)` forces a distinct object, so `==` (reference "
                   "comparison) is false, while `.equals` (content comparison) is true.")
        elif kind == "literal":
            s = rng.choice(["hello", "apcsa", "java", "code", "exam"])
            code = (f'String a = "{s}";\nString b = "{s}";\n'
                    f'System.out.println((a == b) + " " + a.equals(b));')
            val = "true true"
            why = ("Identical String *literals* are interned into the same object, so "
                   "`==` is true here — but relying on this is why you should always "
                   "compare Strings with `.equals`.")
        elif kind == "integer_cache":
            code = ("Integer a = 1000;\nInteger b = 1000;\n"
                    "System.out.println((a == b) + \" \" + a.equals(b));")
            val = "false true"
            why = ("Integers outside the cached range -128..127 are separate objects, "
                   "so `==` compares references and is false; `.equals` compares values.")
        else:
            code = ("Integer a = 100;\nInteger b = 100;\n"
                    "System.out.println((a == b) + \" \" + a.equals(b));")
            val = "true true"
            why = ("Java caches boxed Integers from -128 to 127, so both names refer to "
                   "the same cached object and `==` happens to be true.")
        opts = ["true true", "true false", "false true", "false false"]
        p = mcq(T, MEDIUM, "== versus .equals()", "What is printed?",
                opts, val, why, code=code, lang="java", tags=["equality", "references"])
        if p:
            out.append(p)


def f_pass_by_value(rng, out):
    for _ in range(22):
        a = rng.randint(1, 20)
        kind = rng.choice(["prim", "arr", "reassign"])
        if kind == "prim":
            code = (f"public static void change(int n) {{ n = n * 2; }}\n\n"
                    f"int x = {a};\nchange(x);\nSystem.out.println(x);")
            val = a
            why = ("Java is pass-by-value. `change` gets a **copy** of x; reassigning "
                   "the parameter has no effect on the caller's variable.")
            pool = [a * 2, 0, a + 2]
        elif kind == "arr":
            code = (f"public static void change(int[] arr) {{ arr[0] = {a}; }}\n\n"
                    f"int[] nums = {{0, 1, 2}};\nchange(nums);\n"
                    f"System.out.println(nums[0]);")
            val = a
            why = ("The *reference* is copied, but it still points at the same array "
                   "object, so mutating an element is visible to the caller.")
            pool = [0, 1, a + 1]
        else:
            code = (f"public static void change(int[] arr) {{ arr = new int[]{{{a}, {a}}}; }}\n\n"
                    f"int[] nums = {{7, 8, 9}};\nchange(nums);\n"
                    f"System.out.println(nums[0]);")
            val = 7
            why = ("Reassigning the *parameter* only rebinds the local copy of the "
                   "reference. The caller's `nums` still points at the original array.")
            pool = [a, 0, 8]
        ch = [val] + numeric_distractors(val, rng, 3, pool)
        p = mcq(T, MEDIUM, "Parameter passing", "What is printed?", ch, val, why,
                code=code, lang="java", tags=["methods", "references"])
        if p:
            out.append(p)


# --------------------------------------------------------------------------
# HARD
# --------------------------------------------------------------------------

def f_recursion_trace(rng, out):
    for _ in range(90):
        kind = rng.choice(["mystery_sum", "digits", "fib", "power"])
        n = rng.randint(4, 12)
        if kind == "mystery_sum":
            def m(k):
                return 0 if k <= 0 else k + m(k - 2)
            val = m(n)
            code = (f"public static int mystery(int n) {{\n"
                    f"    if (n <= 0) return 0;\n"
                    f"    return n + mystery(n - 2);\n}}\n\n"
                    f"System.out.println(mystery({n}));")
            why = (f"The calls unwind as {' + '.join(str(k) for k in range(n, 0, -2))} "
                   f"+ 0 = {val}.")
            pool = [n * (n + 1) // 2, val + n, val - n]
        elif kind == "digits":
            x = rng.randint(100, 99999)
            def dsum(k):
                return 0 if k == 0 else jmod(k, 10) + dsum(jdiv(k, 10))
            val = dsum(x)
            code = (f"public static int mystery(int n) {{\n"
                    f"    if (n == 0) return 0;\n"
                    f"    return n % 10 + mystery(n / 10);\n}}\n\n"
                    f"System.out.println(mystery({x}));")
            why = (f"Each call peels off the last digit with `% 10` and recurses on "
                   f"`n / 10`. This sums the digits of {x}: {val}.")
            pool = [len(str(x)), val + 1, int(str(x)[0])]
        elif kind == "fib":
            k = rng.randint(6, 12)
            def fib(i):
                return i if i < 2 else fib(i - 1) + fib(i - 2)
            val = fib(k)
            code = (f"public static int fib(int n) {{\n"
                    f"    if (n < 2) return n;\n"
                    f"    return fib(n - 1) + fib(n - 2);\n}}\n\n"
                    f"System.out.println(fib({k}));")
            why = (f"Standard Fibonacci with fib(0)=0, fib(1)=1. fib({k}) = {val}. "
                   f"(Note this naive version makes exponentially many calls.)")
            pool = [fib(k + 1), fib(k - 1), k * 2]
        else:
            b = rng.randint(2, 4)
            e = rng.randint(3, 7)
            val = b ** e
            code = (f"public static int power(int b, int e) {{\n"
                    f"    if (e == 0) return 1;\n"
                    f"    return b * power(b, e - 1);\n}}\n\n"
                    f"System.out.println(power({b}, {e}));")
            why = f"The recursion multiplies {b} by itself {e} times: {b}^{e} = {val}."
            pool = [b * e, b ** (e - 1), b ** (e + 1)]
        ch = [val] + numeric_distractors(val, rng, 3, pool)
        p = mcq(T, HARD, "Recursion tracing", "What is printed?", ch, val, why,
                code=code, lang="java", tags=["recursion"])
        if p:
            out.append(p)


def f_constructor_order(rng, out):
    names = [("Base", "Derived"), ("Alpha", "Beta"), ("Node", "LeafNode"),
             ("Widget", "Gadget"), ("Item", "SpecialItem"), ("Task", "Chore")]
    for base, sub in names:
        for variant in range(3):
            if variant == 0:
                code = (f"class {base} {{\n"
                        f"    public {base}() {{ System.out.print(\"A\"); }}\n}}\n"
                        f"class {sub} extends {base} {{\n"
                        f"    public {sub}() {{ System.out.print(\"B\"); }}\n}}\n\n"
                        f"new {sub}();")
                val = "AB"
                why = ("An implicit `super()` runs **before** the subclass constructor "
                       "body, so the superclass prints first.")
            elif variant == 1:
                code = (f"class {base} {{\n"
                        f"    public {base}() {{ System.out.print(\"A\"); init(); }}\n"
                        f"    public void init() {{ System.out.print(\"a\"); }}\n}}\n"
                        f"class {sub} extends {base} {{\n"
                        f"    public void init() {{ System.out.print(\"b\"); }}\n"
                        f"    public {sub}() {{ System.out.print(\"B\"); }}\n}}\n\n"
                        f"new {sub}();")
                val = "AbB"
                why = ("The superclass constructor runs first, printing \"A\", then calls "
                       "`init()` — which is **overridden**, so the subclass version prints "
                       "\"b\" even though the subclass constructor body hasn't run yet. "
                       "This is exactly why calling overridable methods from a constructor "
                       "is dangerous.")
            else:
                code = (f"class {base} {{\n"
                        f"    public {base}() {{ this(1); System.out.print(\"A\"); }}\n"
                        f"    public {base}(int n) {{ System.out.print(\"N\"); }}\n}}\n"
                        f"class {sub} extends {base} {{\n"
                        f"    public {sub}() {{ System.out.print(\"B\"); }}\n}}\n\n"
                        f"new {sub}();")
                val = "NAB"
                why = ("`{0}()` delegates with `this(1)` first (prints \"N\"), then finishes "
                       "its own body (\"A\"), and only then does the subclass constructor "
                       "body run (\"B\").".format(base))
            p = mcq(T, HARD, "Constructor execution order",
                    "What is printed?", [val, "AB", "BA", "AbB", "NAB", "ABb", "aAB"],
                    val, why, code=code, lang="java",
                    tags=["constructors", "inheritance"])
            if p:
                out.append(p)


def f_remove_while_iterating(rng, out):
    for _ in range(45):
        vals = [rng.randint(1, 9) for _ in range(6)]
        target = rng.choice(vals)
        lst = list(vals)
        i = 0
        while i < len(lst):
            if lst[i] == target:
                lst.pop(i)
            else:
                i += 1
        buggy = list(vals)
        j = 0
        n = len(buggy)
        res = []
        k = 0
        tmp = list(vals)
        while k < len(tmp):
            if tmp[k] == target:
                tmp.pop(k)
                k += 1  # the classic bug: index advanced after a removal
            else:
                k += 1
        val = "[" + ", ".join(str(x) for x in tmp) + "]"
        correct_str = "[" + ", ".join(str(x) for x in lst) + "]"
        code = ("List<Integer> list = new ArrayList<Integer>(\n"
                "    Arrays.asList(" + ", ".join(str(v) for v in vals) + "));\n"
                "for (int i = 0; i < list.size(); i++) {\n"
                f"    if (list.get(i) == {target}) {{\n"
                "        list.remove(i);\n    }\n}\n"
                "System.out.println(list);")
        why = ("After `remove(i)` every later element shifts left by one, but the `for` "
               "loop still does `i++`. That skips the element that slid into index i, so "
               f"consecutive {target}s survive. Result: {val}"
               + (f" (a correct implementation would give {correct_str})."
                  if val != correct_str else "."))
        pool = [correct_str,
                "[" + ", ".join(str(x) for x in vals) + "]",
                "[]",
                "ConcurrentModificationException"]
        p = mcq(T, HARD, "Removing while iterating",
                "What does this code print?", [val] + str_distractors(val, rng, pool, 3),
                val, why, code=code, lang="java",
                tags=["ArrayList", "bugs", "iteration"])
        if p:
            out.append(p)


def f_java_frq(rng, out):
    specs = [
        ("countOccurrences",
         "Write a method `countOccurrences(int[] arr, int target)` that returns how many "
         "times `target` appears in `arr`.",
         "public static int countOccurrences(int[] arr, int target) {\n"
         "    int count = 0;\n"
         "    for (int v : arr) {\n"
         "        if (v == target) {\n            count++;\n        }\n    }\n"
         "    return count;\n}",
         "Use an accumulator initialized to 0 and an enhanced for-loop, since you never "
         "need the index. O(n) time, O(1) space.", MEDIUM, ["arrays", "loops"]),
        ("isPalindrome",
         "Write a method `isPalindrome(String s)` that returns `true` if `s` reads the "
         "same forwards and backwards. Assume `s` contains only lowercase letters.",
         "public static boolean isPalindrome(String s) {\n"
         "    int lo = 0;\n    int hi = s.length() - 1;\n"
         "    while (lo < hi) {\n"
         "        if (s.charAt(lo) != s.charAt(hi)) {\n            return false;\n        }\n"
         "        lo++;\n        hi--;\n    }\n    return true;\n}",
         "Two pointers walking inward beat building a reversed copy: O(n) time but O(1) "
         "extra space, and it exits early on the first mismatch.", MEDIUM,
         ["String", "two pointers"]),
        ("secondLargest",
         "Write a method `secondLargest(int[] arr)` that returns the second-largest "
         "**distinct** value in `arr`. Assume at least two distinct values exist.",
         "public static int secondLargest(int[] arr) {\n"
         "    int first = Integer.MIN_VALUE;\n    int second = Integer.MIN_VALUE;\n"
         "    for (int v : arr) {\n"
         "        if (v > first) {\n            second = first;\n            first = v;\n"
         "        } else if (v > second && v != first) {\n            second = v;\n        }\n"
         "    }\n    return second;\n}",
         "One pass keeping the top two. The `v != first` guard is what makes it handle "
         "duplicates of the maximum correctly.", HARD, ["arrays"]),
        ("reverseInPlace",
         "Write a method `reverseInPlace(int[] arr)` that reverses `arr` **in place** "
         "(without allocating a second array).",
         "public static void reverseInPlace(int[] arr) {\n"
         "    for (int i = 0; i < arr.length / 2; i++) {\n"
         "        int temp = arr[i];\n"
         "        arr[i] = arr[arr.length - 1 - i];\n"
         "        arr[arr.length - 1 - i] = temp;\n    }\n}",
         "Swap symmetric pairs and stop at the midpoint — looping the full length would "
         "swap everything back and leave the array unchanged.", MEDIUM,
         ["arrays", "in-place"]),
        ("rowSum",
         "Write a method `rowSum(int[][] grid, int r)` that returns the sum of row `r`.",
         "public static int rowSum(int[][] grid, int r) {\n"
         "    int sum = 0;\n"
         "    for (int c = 0; c < grid[r].length; c++) {\n"
         "        sum += grid[r][c];\n    }\n    return sum;\n}",
         "In Java a 2D array is an array of row arrays, so `grid[r].length` is the width "
         "of that particular row — which matters for ragged arrays.", EASY,
         ["2D arrays"]),
        ("countVowels",
         "Write a method `countVowels(String s)` that returns the number of vowels "
         "(a, e, i, o, u) in `s`. Assume `s` is lowercase.",
         "public static int countVowels(String s) {\n"
         "    int count = 0;\n"
         "    for (int i = 0; i < s.length(); i++) {\n"
         "        if (\"aeiou\".indexOf(s.charAt(i)) >= 0) {\n            count++;\n        }\n"
         "    }\n    return count;\n}",
         "`\"aeiou\".indexOf(c)` returns -1 when the char isn't a vowel, which collapses "
         "five `||` comparisons into one test.", EASY, ["String", "loops"]),
        ("removeEvens",
         "Write a method `removeEvens(List<Integer> list)` that removes every even value "
         "from `list`.",
         "public static void removeEvens(List<Integer> list) {\n"
         "    int i = 0;\n"
         "    while (i < list.size()) {\n"
         "        if (list.get(i) % 2 == 0) {\n            list.remove(i);\n"
         "        } else {\n            i++;\n        }\n    }\n}",
         "Only advance `i` when you *don't* remove. Incrementing unconditionally is the "
         "classic skipped-element bug.", HARD, ["ArrayList", "bugs"]),
        ("isSorted",
         "Write a method `isSorted(int[] arr)` that returns `true` if `arr` is in "
         "non-decreasing order.",
         "public static boolean isSorted(int[] arr) {\n"
         "    for (int i = 1; i < arr.length; i++) {\n"
         "        if (arr[i] < arr[i - 1]) {\n            return false;\n        }\n    }\n"
         "    return true;\n}",
         "Start at index 1 and compare backwards so you never read `arr[i+1]` out of "
         "bounds. An empty or single-element array is vacuously sorted.", MEDIUM,
         ["arrays"]),
        ("binarySearch",
         "Write a method `binarySearch(int[] sorted, int target)` that returns the index "
         "of `target` in the ascending array `sorted`, or -1 if absent.",
         "public static int binarySearch(int[] sorted, int target) {\n"
         "    int lo = 0;\n    int hi = sorted.length - 1;\n"
         "    while (lo <= hi) {\n"
         "        int mid = lo + (hi - lo) / 2;\n"
         "        if (sorted[mid] == target) {\n            return mid;\n"
         "        } else if (sorted[mid] < target) {\n            lo = mid + 1;\n"
         "        } else {\n            hi = mid - 1;\n        }\n    }\n    return -1;\n}",
         "`lo + (hi - lo) / 2` avoids integer overflow that `(lo + hi) / 2` can hit on "
         "large arrays. The loop condition must be `<=` or single-element ranges are "
         "never examined. O(log n).", HARD, ["searching", "arrays"]),
        ("sumDigits",
         "Write a method `sumDigits(int n)` that returns the sum of the digits of a "
         "non-negative `n`.",
         "public static int sumDigits(int n) {\n    int sum = 0;\n"
         "    while (n > 0) {\n        sum += n % 10;\n        n /= 10;\n    }\n"
         "    return sum;\n}",
         "`% 10` peels off the last digit and `/ 10` (integer division) drops it. "
         "Note `sumDigits(0)` returns 0 because the loop never runs.", EASY,
         ["loops", "math"]),
        ("countAbove",
         "Write a method `countAbove(int[][] grid, int threshold)` that returns how many "
         "values in the 2D array exceed `threshold`.",
         "public static int countAbove(int[][] grid, int threshold) {\n    int count = 0;\n"
         "    for (int[] row : grid) {\n        for (int v : row) {\n"
         "            if (v > threshold) {\n                count++;\n            }\n"
         "        }\n    }\n    return count;\n}",
         "Nested enhanced for-loops: the outer one yields each row array, the inner one "
         "each element of that row.", MEDIUM, ["2D arrays"]),
        ("mergeSorted",
         "Write a method `mergeSorted(int[] a, int[] b)` that merges two ascending arrays "
         "into one new ascending array.",
         "public static int[] mergeSorted(int[] a, int[] b) {\n"
         "    int[] out = new int[a.length + b.length];\n"
         "    int i = 0, j = 0, k = 0;\n"
         "    while (i < a.length && j < b.length) {\n"
         "        if (a[i] <= b[j]) {\n            out[k++] = a[i++];\n"
         "        } else {\n            out[k++] = b[j++];\n        }\n    }\n"
         "    while (i < a.length) {\n        out[k++] = a[i++];\n    }\n"
         "    while (j < b.length) {\n        out[k++] = b[j++];\n    }\n"
         "    return out;\n}",
         "The two drain loops afterward are essential — the main loop stops as soon as "
         "*either* input runs out. O(n + m).", HARD, ["arrays", "merging"]),
    ]
    for name, prompt, sol, expl, diff, tags in specs:
        p = frq(T, diff, name, prompt, sol, "java", expl, tags=tags)
        if p:
            out.append(p)


FAMILIES = [f_int_arithmetic, f_string_methods, f_incr_decr, f_boolean_logic,
            f_casting, f_arraylist_ops, f_loop_trace_java, f_polymorphism,
            f_equality, f_pass_by_value, f_recursion_trace, f_constructor_order,
            f_remove_while_iterating, f_java_frq]


def generate(rng):
    out = []
    for fam in FAMILIES:
        fam(rng, out)
    return out
