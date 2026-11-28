"""CS-concept problem families: complexity, number systems, logic, AP CSP topics."""

from gen_core import mcq, frq, numeric_distractors, str_distractors, EASY, MEDIUM, HARD

T = "CS Concepts"


def f_number_systems(rng, out):
    for _ in range(50):
        kind = rng.choice(["d2b", "b2d", "d2h", "h2d", "bits", "add_bin"])
        if kind == "d2b":
            n = rng.randint(5, 255)
            val = format(n, "b")
            why = (f"Repeatedly divide by 2 and read the remainders bottom-up: "
                   f"{n} = {val} in binary "
                   f"({' + '.join(str(2 ** i) for i, b in enumerate(reversed(val)) if b == '1')}).")
            pool = [format(n + 1, "b"), format(n - 1, "b"), val[::-1],
                    format(n * 2, "b")]
            prompt = f"What is the decimal number **{n}** written in binary?"
        elif kind == "b2d":
            n = rng.randint(5, 255)
            b = format(n, "b")
            val = str(n)
            why = (f"Each 1 contributes its place value: "
                   f"{' + '.join(str(2 ** i) for i, d in enumerate(reversed(b)) if d == '1')}"
                   f" = {n}.")
            pool = [str(n + 1), str(n - 1), str(int(b)), str(n * 2)]
            prompt = f"What is the binary number **{b}** in decimal?"
        elif kind == "d2h":
            n = rng.randint(16, 4095)
            val = format(n, "X")
            why = (f"{n} in hex is {val}. Each hex digit maps to exactly 4 bits, which is "
                   f"why hex is used as shorthand for binary.")
            pool = [format(n + 1, "X"), format(n - 1, "X"), format(n, "b")[:4],
                    format(n // 16, "X")]
            prompt = f"What is the decimal number **{n}** in hexadecimal?"
        elif kind == "h2d":
            n = rng.randint(16, 4095)
            h = format(n, "X")
            val = str(n)
            why = (f"Expand by powers of 16: "
                   f"{' + '.join(f'{int(d, 16)}x16^{len(h) - 1 - i}' for i, d in enumerate(h))}"
                   f" = {n}.")
            pool = [str(n + 1), str(n - 1), str(int(h, 8)) if all(c in '01234567' for c in h) else str(n * 2),
                    str(n * 16)]
            prompt = f"What is the hexadecimal number **0x{h}** in decimal?"
        elif kind == "bits":
            k = rng.randint(3, 12)
            val = str(2 ** k)
            why = (f"{k} bits have 2^{k} = {val} distinct patterns, so they can represent "
                   f"{val} different values (e.g. 0 through {2 ** k - 1} unsigned).")
            pool = [str(2 ** k - 1), str(2 * k), str(2 ** (k + 1)), str(k ** 2)]
            prompt = f"How many distinct values can be represented with **{k} bits**?"
        else:
            a = rng.randint(3, 60)
            b = rng.randint(3, 60)
            val = format(a + b, "b")
            why = (f"{format(a, 'b')} is {a} and {format(b, 'b')} is {b}; "
                   f"{a} + {b} = {a + b}, which is {val} in binary.")
            pool = [format(a * b, "b"), format(abs(a - b), "b"),
                    format(a + b + 1, "b"),
                    str(int(format(a, 'b')) + int(format(b, 'b')))]
            prompt = (f"What is the sum of the binary numbers **{format(a, 'b')}** and "
                      f"**{format(b, 'b')}**, expressed in binary?")
        p = mcq(T, EASY if kind in ("bits", "b2d", "d2b") else MEDIUM,
                "Number systems", prompt,
                [val] + str_distractors(val, rng, pool, 3), val, why,
                tags=["binary", "number systems"])
        if p:
            out.append(p)


def f_big_o(rng, out):
    items = [
        ("A single loop from 0 to n - 1 doing constant work per iteration.",
         "O(n)", "The body runs n times and each run costs O(1)."),
        ("Two loops, one after the other, each running n times.",
         "O(n)", "Sequential work adds: n + n = 2n, and constant factors drop out."),
        ("Two nested loops each running n times.",
         "O(n^2)", "Nested work multiplies: n * n."),
        ("A loop that halves n each iteration until it reaches 1.",
         "O(log n)", "The number of halvings to reach 1 from n is log2(n)."),
        ("Binary search on a sorted array of n elements.",
         "O(log n)", "Each comparison eliminates half the remaining range."),
        ("Linear search on an unsorted array of n elements (worst case).",
         "O(n)", "In the worst case every element must be examined."),
        ("Selection sort on n elements.",
         "O(n^2)", "Each of n passes scans the remaining unsorted suffix."),
        ("Merge sort on n elements.",
         "O(n log n)", "log n levels of recursion, each doing O(n) merging work."),
        ("Naive recursive Fibonacci, fib(n) = fib(n-1) + fib(n-2).",
         "O(2^n)", "The call tree branches twice at nearly every node."),
        ("Memoized recursive Fibonacci.",
         "O(n)", "Each of the n subproblems is computed exactly once."),
        ("Accessing an element of an array by index.",
         "O(1)", "Address arithmetic reaches any slot in constant time."),
        ("Inserting at the front of an array-backed list of n elements.",
         "O(n)", "Every existing element must shift one slot right."),
        ("Looking up a key in a hash map (average case).",
         "O(1)", "The hash sends you straight to a bucket."),
        ("A nested loop where the inner loop runs i times for outer index i.",
         "O(n^2)", "1 + 2 + ... + n = n(n+1)/2, which is still quadratic."),
        ("Three nested loops each running n times.",
         "O(n^3)", "n * n * n."),
        ("A loop running n times whose body performs a binary search.",
         "O(n log n)", "n iterations times O(log n) work each."),
        ("Checking whether a string of length n is a palindrome with two pointers.",
         "O(n)", "The pointers together traverse the string once."),
        ("Finding the maximum of an unsorted array of n elements.",
         "O(n)", "Every element must be inspected at least once."),
        ("Appending to the end of a dynamic array (amortized).",
         "O(1)", "Occasional doubling resizes average out to constant time."),
        ("Building all pairs (i, j) with i < j from n elements.",
         "O(n^2)", "There are n(n-1)/2 such pairs."),
    ]
    options = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n^2)", "O(n^3)", "O(2^n)"]
    for desc, val, why in items:
        for phrasing in range(2):
            prompt = ("What is the time complexity of the following?\n\n" + desc
                      if phrasing == 0 else
                      "Which Big-O classification best describes this?\n\n" + desc)
            p = mcq(T, MEDIUM, "Big-O complexity", prompt,
                    [val] + str_distractors(val, rng, options, 3), val,
                    why + " Big-O describes how the work grows as n grows, ignoring "
                           "constant factors and lower-order terms.",
                    tags=["complexity", "big-o"])
            if p:
                out.append(p)


def f_logic(rng, out):
    for _ in range(36):
        kind = rng.choice(["demorgan", "truth", "simplify", "shortcircuit"])
        if kind == "demorgan":
            a, b = rng.choice([("x > 5", "y < 3"), ("a == b", "c != d"),
                               ("isReady", "isDone"), ("n % 2 == 0", "n > 10"),
                               ("found", "count > 0")])
            expr = f"!({a} && {b})"
            val = f"!{a} || !{b}" if " " not in a else f"!({a}) || !({b})"
            why = ("De Morgan's law: negating an AND distributes as an OR of the "
                   "negations. `!(P && Q)` is equivalent to `!P || !Q`.")
            pool = [f"!({a}) && !({b})", f"({a}) || ({b})", f"!({a}) || ({b})",
                    f"({a}) && !({b})"]
            prompt = f"Which expression is logically equivalent to `{expr}`?"
        elif kind == "truth":
            p1 = rng.choice([True, False])
            q1 = rng.choice([True, False])
            r1 = rng.choice([True, False])
            form = rng.choice(["and_or", "not_and", "or_not"])
            if form == "and_or":
                expr = "p && q || r"
                val = (p1 and q1) or r1
                why = ("`&&` binds tighter than `||`, so this groups as `(p && q) || r`: "
                       f"({str(p1).lower()} && {str(q1).lower()}) = "
                       f"{str(p1 and q1).lower()}, then || {str(r1).lower()} = "
                       f"{str(val).lower()}.")
            elif form == "not_and":
                expr = "!p && q"
                val = (not p1) and q1
                why = (f"`!` binds tightest: !{str(p1).lower()} = {str(not p1).lower()}, "
                       f"then && {str(q1).lower()} = {str(val).lower()}.")
            else:
                expr = "p || !q && r"
                val = p1 or ((not q1) and r1)
                why = ("Precedence is `!` then `&&` then `||`, so this is "
                       f"`p || ((!q) && r)` = {str(val).lower()}.")
            code = (f"boolean p = {str(p1).lower()}, q = {str(q1).lower()}, "
                    f"r = {str(r1).lower()};\nSystem.out.println({expr});")
            p = mcq(T, MEDIUM, "Boolean logic", "What is printed?",
                    ["true", "false", "1", "0"], str(val).lower(), why,
                    code=code, lang="java", tags=["logic", "boolean"])
            if p:
                out.append(p)
            continue
        elif kind == "simplify":
            choice = rng.choice([
                ("if (x) return true; else return false;", "return x;",
                 "The if/else just re-derives the value of the condition itself."),
                ("if (!x) return false; else return true;", "return x;",
                 "Both branches return the condition's own truth value."),
                ("x == true", "x",
                 "Comparing a boolean to `true` is redundant — and a typo of `=` for "
                 "`==` there is a classic bug."),
                ("!(a < b)", "a >= b",
                 "Negating `<` gives `>=`, the complementary relation."),
                ("!(a == b)", "a != b", "Negating equality is inequality."),
                ("a && true", "a", "ANDing with true is the identity."),
                ("a || false", "a", "ORing with false is the identity."),
            ])
            expr, val, why = choice
            pool = ["return !x;", "x != true", "a > b", "a == b", "!a", "true", "false",
                    "return true;", "a <= b"]
            prompt = f"Which is the simplest equivalent of `{expr}`?"
            p = mcq(T, EASY, "Simplifying boolean expressions", prompt,
                    [val] + str_distractors(val, rng, pool, 3), val, why,
                    tags=["logic", "boolean"])
            if p:
                out.append(p)
            continue
        else:
            code = ("int[] arr = {};\n"
                    "if (arr.length > 0 && arr[0] == 5) {\n"
                    "    System.out.println(\"yes\");\n"
                    "} else {\n    System.out.println(\"no\");\n}")
            val = "no"
            why = ("`&&` **short-circuits**: because `arr.length > 0` is false, "
                   "`arr[0]` is never evaluated, so no exception occurs. Swapping the "
                   "operands would throw.")
            p = mcq(T, MEDIUM, "Short-circuit evaluation", "What is printed?",
                    [val, "yes", "ArrayIndexOutOfBoundsException",
                     "The code does not compile"], val, why,
                    code=code, lang="java", tags=["logic", "short-circuit"])
            if p:
                out.append(p)
            continue
        p = mcq(T, MEDIUM, "De Morgan's laws", prompt,
                [val] + str_distractors(val, rng, pool, 3), val, why,
                tags=["logic", "de morgan"])
        if p:
            out.append(p)


def f_concepts_bank(rng, out):
    """Conceptual questions spanning AP CSA and AP CSP course topics."""
    items = [
        # --- data structures -------------------------------------------------
        ("Which data structure removes elements in **last-in, first-out** order?",
         "Stack", ["Queue", "Linked list", "Hash map"],
         "A stack's push/pop both act on the same end, giving LIFO order. Method-call "
         "frames are managed this way.", EASY, ["data structures"]),
        ("Which data structure removes elements in **first-in, first-out** order?",
         "Queue", ["Stack", "Binary tree", "Set"],
         "A queue enqueues at the back and dequeues from the front — like a line of "
         "people.", EASY, ["data structures"]),
        ("Which structure guarantees that no duplicate values are stored?",
         "Set", ["List", "Array", "Queue"],
         "A set stores each distinct value at most once; adding an existing value is a "
         "no-op.", EASY, ["data structures"]),
        ("Which structure maps keys to values with average O(1) lookup?",
         "Hash map", ["Array", "Linked list", "Stack"],
         "Hashing converts a key into a bucket index directly, avoiding a scan.",
         EASY, ["data structures"]),
        ("What is the main advantage of a linked list over an array?",
         "Inserting or deleting in the middle does not require shifting elements",
         ["Elements can be accessed by index in O(1)",
          "It uses less memory per element",
          "Its elements are stored contiguously in memory"],
         "Linked lists trade O(1) indexing for cheap structural edits — you only relink "
         "a couple of pointers.", MEDIUM, ["data structures"]),
        # --- algorithms ------------------------------------------------------
        ("What must be true of an array before binary search can be used on it?",
         "It must be sorted", ["It must contain no duplicates",
                               "It must have an even number of elements",
                               "It must contain only positive numbers"],
         "Binary search relies on being able to discard half the range based on one "
         "comparison, which only works if the data is ordered.", EASY, ["searching"]),
        ("Which sorting algorithm repeatedly selects the smallest remaining element and "
         "places it at the front?",
         "Selection sort", ["Insertion sort", "Merge sort", "Quicksort"],
         "That selection step is exactly what gives the algorithm its name.",
         EASY, ["sorting"]),
        ("Which sorting algorithm builds a sorted prefix by shifting each new element "
         "backwards into place?",
         "Insertion sort", ["Selection sort", "Merge sort", "Bubble sort"],
         "Insertion sort is O(n) on already-sorted input, which makes it a good choice "
         "for nearly-sorted data.", MEDIUM, ["sorting"]),
        ("Which sorting algorithm uses a divide-and-conquer strategy with guaranteed "
         "O(n log n) time?",
         "Merge sort", ["Selection sort", "Insertion sort", "Bubble sort"],
         "Merge sort splits in half, sorts each half recursively, and merges — always "
         "O(n log n), at the cost of O(n) extra space.", MEDIUM, ["sorting"]),
        ("A sorting algorithm is called **stable** when:",
         "Equal elements keep their original relative order",
         ["It never crashes on large inputs", "It uses no extra memory",
          "Its running time does not depend on the input order"],
         "Stability matters when you sort by one key after another — an unstable sort "
         "would scramble the earlier ordering.", HARD, ["sorting"]),
        # --- recursion -------------------------------------------------------
        ("Every correct recursive method must have:",
         "A base case that stops the recursion",
         ["A loop inside it", "At least two parameters",
          "A return type of void"],
         "Without a base case the calls never stop and the call stack overflows.",
         EASY, ["recursion"]),
        ("What error occurs when recursion never reaches its base case?",
         "StackOverflowError", ["NullPointerException",
                                "ArrayIndexOutOfBoundsException", "ArithmeticException"],
         "Each pending call occupies a stack frame; unbounded recursion exhausts the "
         "call stack.", MEDIUM, ["recursion"]),
        # --- OOP -------------------------------------------------------------
        ("Hiding an object's internal state behind methods is called:",
         "Encapsulation", ["Inheritance", "Polymorphism", "Recursion"],
         "Encapsulation lets a class change its internals without breaking callers.",
         EASY, ["OOP"]),
        ("Calling the same method name on different object types and getting different "
         "behavior is called:",
         "Polymorphism", ["Encapsulation", "Abstraction", "Composition"],
         "Java resolves overridden instance methods using the object's runtime type.",
         EASY, ["OOP"]),
        ("What does the `private` access modifier mean in Java?",
         "The member is accessible only within its own class",
         ["The member cannot be changed after initialization",
          "The member is shared by all instances",
          "The member is accessible to subclasses only"],
         "`final` means unchangeable, `static` means shared, `protected` means "
         "subclass-visible — `private` is class-only.", MEDIUM, ["OOP", "Java"]),
        ("What does the `static` keyword indicate about a field?",
         "It belongs to the class, with one copy shared by all instances",
         ["It cannot be reassigned", "It is visible only inside its class",
          "It is initialized lazily"],
         "Static members are accessed through the class itself and exist even when no "
         "object has been created.", MEDIUM, ["OOP", "Java"]),
        ("An **interface** in Java primarily specifies:",
         "A contract of method signatures that implementing classes must provide",
         ["A complete implementation that subclasses inherit",
          "The memory layout of an object",
          "A way to prevent a class from being subclassed"],
         "Interfaces describe *what* a type can do, leaving *how* to each implementer, "
         "which lets unrelated classes be used interchangeably.", MEDIUM, ["OOP"]),
        ("What distinguishes method **overloading** from **overriding**?",
         "Overloading defines several methods with the same name but different "
         "parameter lists; overriding replaces a superclass method",
         ["Overloading happens at runtime; overriding happens at compile time",
          "Overloading requires inheritance; overriding does not",
          "They are two names for the same mechanism"],
         "Overload resolution is a compile-time decision based on argument types; "
         "override dispatch is a runtime decision based on the object.",
         HARD, ["OOP"]),
        # --- general CS ------------------------------------------------------
        ("A **variable** in a program is best described as:",
         "A named location that stores a value which can change",
         ["A fixed value that never changes", "A block of reusable code",
          "A way to repeat instructions"],
         "Contrast with a constant (fixed value) and a method (reusable code).",
         EASY, ["fundamentals"]),
        ("What is an **algorithm**?",
         "A finite sequence of well-defined steps that solves a problem",
         ["Any program written in Java", "A data structure for storing values",
          "A syntax error detected by the compiler"],
         "Algorithms are language-independent — the same algorithm can be written in "
         "Java, Python, or pseudocode.", EASY, ["fundamentals"]),
        ("A **syntax error** is detected:",
         "By the compiler, before the program runs",
         ["Only when a user enters bad input", "By the operating system at shutdown",
          "Never — it silently produces wrong output"],
         "Syntax errors break the grammar of the language. Logic errors, by contrast, "
         "compile and run but produce wrong results.", EASY, ["fundamentals"]),
        ("A program compiles and runs but prints the wrong answer. This is a:",
         "Logic error", ["Syntax error", "Compile-time error", "Type error"],
         "Logic errors are the hardest class to find precisely because nothing complains "
         "— you need tests to catch them.", EASY, ["debugging"]),
        ("**Abstraction** in computer science means:",
         "Hiding unnecessary detail so you can reason at a higher level",
         ["Making a program run faster", "Removing all comments from code",
          "Converting decimal numbers to binary"],
         "Method names, classes, and APIs are all abstractions — you use them without "
         "knowing their internals.", EASY, ["fundamentals"]),
        ("Which is a benefit of decomposing a program into methods?",
         "Each piece can be tested and reused independently",
         ["The program always runs faster",
          "It reduces the size of the compiled file",
          "It removes the need for variables"],
         "Decomposition is about managing complexity and enabling reuse, not raw speed.",
         EASY, ["fundamentals"]),
        # --- AP CSP style ----------------------------------------------------
        ("**Lossless** compression differs from **lossy** compression in that:",
         "The original data can be reconstructed exactly",
         ["It always produces smaller files",
          "It can only be applied to text",
          "It requires no additional processing time"],
         "Lossy formats (JPEG, MP3) discard detail for greater size reduction; lossless "
         "(PNG, ZIP) preserves every bit but compresses less.", MEDIUM,
         ["data", "AP CSP"]),
        ("Data sent across the Internet is broken into:",
         "Packets that may travel different routes and are reassembled at the destination",
         ["A single continuous stream that must follow one fixed path",
          "Files that are encrypted by the router",
          "Frames that are discarded if they arrive out of order"],
         "Packet switching is what makes the Internet fault-tolerant: if one path fails, "
         "packets route around it.", MEDIUM, ["internet", "AP CSP"]),
        ("What makes the Internet **fault-tolerant**?",
         "Redundant paths between endpoints, so failures can be routed around",
         ["Every device stores a full copy of the web",
          "Packets are always sent twice",
          "A single central server verifies all traffic"],
         "Redundancy plus packet switching means no single link is critical.",
         MEDIUM, ["internet", "AP CSP"]),
        ("The **digital divide** refers to:",
         "Unequal access to computing technology across groups and regions",
         ["The gap between analog and digital signals",
          "The separation of hardware from software",
          "The difference between binary and decimal"],
         "It's a question of equity in access — and it shapes who benefits from "
         "computing innovations.", EASY, ["impacts", "AP CSP"]),
        ("An algorithm trained on unrepresentative data may exhibit:",
         "Algorithmic bias that disadvantages under-represented groups",
         ["Faster average running time", "Reduced memory usage",
          "Guaranteed correctness on new inputs"],
         "Bias in the training data is reproduced, and often amplified, in the model's "
         "outputs.", MEDIUM, ["impacts", "AP CSP"]),
        ("**Personally identifiable information (PII)** is:",
         "Data that can be used to identify a specific individual",
         ["Any data stored in the cloud", "Data that has been encrypted",
          "Publicly published source code"],
         "Names, addresses, and ID numbers are PII; combining several non-identifying "
         "fields can also become identifying.", EASY, ["impacts", "AP CSP"]),
        ("What is the purpose of **encryption**?",
         "To encode data so only authorized parties can read it",
         ["To make files smaller", "To speed up network transmission",
          "To detect syntax errors in code"],
         "Encryption protects confidentiality; compression (a different goal) reduces "
         "size.", EASY, ["security", "AP CSP"]),
        ("In **symmetric** encryption:",
         "The same key is used to encrypt and to decrypt",
         ["A public key encrypts and a private key decrypts",
          "No key is required", "The key changes with every byte"],
         "Public-key (asymmetric) encryption is the one that uses a key pair; symmetric "
         "is faster but requires sharing the secret safely.", MEDIUM,
         ["security", "AP CSP"]),
        ("A **heuristic** algorithm is used when:",
         "An exact solution is too slow to compute, so a good-enough answer is accepted",
         ["The problem has no solution at all",
          "The program must run on a single processor",
          "The input data is already sorted"],
         "Heuristics trade guaranteed optimality for tractable running time — common for "
         "problems with no known efficient exact algorithm.", HARD,
         ["algorithms", "AP CSP"]),
        ("A problem is called **undecidable** when:",
         "No algorithm can solve it correctly for every possible input",
         ["It takes more than a year to compute",
          "It requires more than 64 bits of memory",
          "Its solution depends on user input"],
         "Undecidability is a hard limit on what computation can do, not a matter of "
         "having a faster machine. The halting problem is the classic example.",
         HARD, ["theory", "AP CSP"]),
        ("**Parallel computing** improves performance by:",
         "Splitting a problem into parts that execute simultaneously",
         ["Running the same instructions twice for accuracy",
          "Compressing data before processing it",
          "Using a faster programming language"],
         "Speedup is limited by the portion that must stay sequential — that's Amdahl's "
         "law.", MEDIUM, ["parallel", "AP CSP"]),
        ("If a task takes 60 seconds sequentially and its parallel portion (40 seconds) "
         "is split across 4 processors, the new total time is:",
         "30 seconds", ["15 seconds", "20 seconds", "60 seconds"],
         "The 20 sequential seconds cannot be sped up; the 40 parallel seconds become "
         "40 / 4 = 10. Total = 20 + 10 = 30 seconds.", HARD, ["parallel", "AP CSP"]),
        ("An **API** is best described as:",
         "A published set of operations one program offers for another to call",
         ["A programming language", "A type of database",
          "A hardware component inside the CPU"],
         "APIs are abstraction boundaries: you call the operations without knowing how "
         "they're implemented.", EASY, ["fundamentals", "AP CSP"]),
        ("**Open source** software is characterized by:",
         "Source code that is freely available to view, modify, and redistribute",
         ["Software that costs nothing but hides its code",
          "Software that runs only in a browser",
          "Software written without any license"],
         "Free-of-charge and open-source are different things; open source is about "
         "access to the code, governed by a license.", EASY, ["impacts", "AP CSP"]),
        ("A **simulation** is most useful when:",
         "Real-world experiments would be too costly, slow, or dangerous",
         ["An exact mathematical formula is already known",
          "The data set is very small",
          "The program must produce identical output every run"],
         "Simulations model reality with simplifying assumptions — which is also their "
         "main limitation.", MEDIUM, ["modeling", "AP CSP"]),
        ("Which best describes **metadata**?",
         "Data that describes other data, such as a photo's timestamp and location",
         ["Data that has been encrypted",
          "The largest value in a data set",
          "Data stored on a remote server"],
         "Metadata can be revealing even when the underlying content is private.",
         EASY, ["data", "AP CSP"]),
        ("Why is **binary** used to represent data in computers?",
         "Physical components reliably distinguish two states, such as on and off",
         ["Binary numbers are shorter than decimal ones",
          "Humans find binary easier to read",
          "Binary avoids all rounding errors"],
         "Two clearly separated voltage levels are far more noise-resistant than ten "
         "would be.", EASY, ["data", "AP CSP"]),
        ("An integer computation produces a result too large for its data type. This is:",
         "Overflow", ["Round-off error", "A syntax error", "Truncation"],
         "In Java an `int` overflow silently wraps around to a negative number rather "
         "than raising an error.", MEDIUM, ["data", "AP CSP"]),
        ("Why can `0.1 + 0.2 == 0.3` evaluate to false?",
         "Floating-point values are binary approximations of decimal fractions",
         ["Addition is not associative in Java",
          "The compiler reorders the operands",
          "0.3 is stored as an integer"],
         "Compare floating-point numbers with a small tolerance (|a - b| < epsilon) "
         "rather than `==`.", HARD, ["data", "numerics"]),
    ]
    for prompt, val, distract, why, diff, tags in items:
        for phrase in range(2):
            q = prompt if phrase == 0 else prompt + "\n\n(Select the best answer.)"
            p = mcq(T, diff, "Concept check", q, [val] + distract, val, why,
                    tags=tags)
            if p:
                out.append(p)


def f_cs_frq(rng, out):
    specs = [
        ("Explain Big-O", MEDIUM,
         "In two or three sentences, explain what it means for an algorithm to run in "
         "O(n log n) time, and give one example of such an algorithm.",
         "O(n log n) means that as the input size n grows, the number of basic operations\n"
         "grows in proportion to n multiplied by log n. Doubling the input a bit more\n"
         "than doubles the work -- much better than O(n^2), slightly worse than O(n).\n\n"
         "Merge sort is the standard example: it splits the input in half log n times,\n"
         "and each level of the recursion does O(n) work merging the pieces back together.",
         "text",
         "A good answer names the growth relationship, contrasts it with a neighboring "
         "class, and gives a concrete algorithm.", ["complexity"]),
        ("Compare stacks and queues", EASY,
         "Describe the difference between a stack and a queue, and give one realistic "
         "use for each.",
         "A stack is LIFO: the last item pushed is the first popped. A queue is FIFO:\n"
         "items leave in the order they arrived.\n\n"
         "Stack: the call stack tracking nested method invocations, or an undo history\n"
         "where the most recent action is reversed first.\n\n"
         "Queue: a print spooler or a customer service line, where fairness requires\n"
         "serving requests in arrival order.", "text",
         "The key contrast is *which end* removal happens from relative to insertion.",
         ["data structures"]),
        ("Debug a loop", MEDIUM,
         "The method below is supposed to return the sum of an array, but it throws an "
         "exception. Identify the bug and give the corrected line.",
         "The condition should be `i < arr.length`, not `i <= arr.length`.\n\n"
         "Corrected:\n"
         "    for (int i = 0; i < arr.length; i++) {\n\n"
         "Valid indices are 0 through arr.length - 1. With `<=` the final iteration\n"
         "reads arr[arr.length], which is one past the end and throws\n"
         "ArrayIndexOutOfBoundsException.", "text",
         "Classic off-by-one. The fix is a one-character change, but articulating *why* "
         "the bound is exclusive is the point.",
         ["debugging", "loops"]),
        ("Choose a data structure", HARD,
         "You need to check, hundreds of thousands of times, whether a given username is "
         "already taken. Which data structure would you use and why? What is the "
         "complexity of each check?",
         "Use a hash set (or hash map if you also need associated data).\n\n"
         "Each membership test is O(1) on average: the username is hashed to a bucket\n"
         "index and only that bucket is examined, so the cost does not grow with the\n"
         "number of stored usernames.\n\n"
         "The alternatives are worse: scanning a list is O(n) per check, and a sorted\n"
         "array with binary search is O(log n) per check but O(n) per insertion.", "text",
         "The reasoning should connect the *access pattern* (many membership tests) to "
         "the structure whose strength matches it.", ["data structures", "complexity"]),
        ("Explain recursion", EASY,
         "Explain in your own words what recursion is, and what two parts every "
         "recursive method needs.",
         "Recursion is when a method solves a problem by calling itself on a smaller\n"
         "version of the same problem.\n\n"
         "Every recursive method needs:\n"
         "1. A base case -- an input simple enough to answer directly, with no further\n"
         "   call. This is what stops the recursion.\n"
         "2. A recursive case that makes progress toward the base case, so the input\n"
         "   actually shrinks on each call.\n\n"
         "Missing or unreachable base cases cause infinite recursion and a\n"
         "StackOverflowError.", "text",
         "Both parts matter: a base case that exists but is never reached is just as "
         "broken as no base case at all.", ["recursion"]),
    ]
    for title, diff, prompt, sol, lang, expl, tags in specs:
        p = frq(T, diff, title, prompt, sol, lang, expl, tags=tags)
        if p:
            out.append(p)


FAMILIES = [f_number_systems, f_big_o, f_logic, f_concepts_bank, f_cs_frq]


def generate(rng):
    out = []
    for fam in FAMILIES:
        fam(rng, out)
    return out
