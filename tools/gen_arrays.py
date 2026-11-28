"""Array and 2D-array problem families."""

from gen_core import mcq, frq, numeric_distractors, str_distractors, EASY, MEDIUM, HARD

T = "Arrays"


def f_indexing(rng, out):
    for _ in range(40):
        n = rng.randint(4, 8)
        vals = [rng.randint(1, 50) for _ in range(n)]
        kind = rng.choice(["last", "oob", "length", "first_last_sum"])
        if kind == "last":
            code = (f"int[] arr = {{{', '.join(str(v) for v in vals)}}};\n"
                    "System.out.println(arr[arr.length - 1]);")
            val = vals[-1]
            why = (f"Valid indices run 0..{n - 1}, so the last element is at "
                   f"`arr.length - 1` = {n - 1}, which holds {vals[-1]}.")
            pool = [vals[0], n, vals[-2]]
            ch = [val] + numeric_distractors(val, rng, 3, pool)
            p = mcq(T, EASY, "Array indexing", "What is printed?", ch, val, why,
                    code=code, lang="java", tags=["arrays", "indexing"])
        elif kind == "oob":
            code = (f"int[] arr = new int[{n}];\n"
                    f"arr[{n}] = 5;\nSystem.out.println(arr[0]);")
            val = "ArrayIndexOutOfBoundsException"
            why = (f"`new int[{n}]` creates valid indices 0..{n - 1}. Writing to index "
                   f"{n} throws `ArrayIndexOutOfBoundsException` at runtime — it compiles "
                   f"fine.")
            p = mcq(T, EASY, "Out-of-bounds access", "What happens when this runs?",
                    [val, "0", "5", "The code does not compile",
                     "NullPointerException"], val, why,
                    code=code, lang="java", tags=["arrays", "exceptions"])
        elif kind == "length":
            code = (f"int[] arr = {{{', '.join(str(v) for v in vals)}}};\n"
                    "System.out.println(arr.length);")
            val = n
            why = (f"`length` is a **field** on arrays (no parentheses) and counts the "
                   f"elements: {n}. Contrast `String.length()` and `List.size()`.")
            ch = [val] + numeric_distractors(val, rng, 3, [n - 1, n + 1, vals[0]])
            p = mcq(T, EASY, "Array length", "What is printed?", ch, val, why,
                    code=code, lang="java", tags=["arrays"])
        else:
            code = (f"int[] arr = {{{', '.join(str(v) for v in vals)}}};\n"
                    "System.out.println(arr[0] + arr[arr.length - 1]);")
            val = vals[0] + vals[-1]
            why = f"arr[0] = {vals[0]} and arr[{n - 1}] = {vals[-1]}; their sum is {val}."
            ch = [val] + numeric_distractors(val, rng, 3, [vals[0], vals[-1], sum(vals)])
            p = mcq(T, EASY, "Array indexing", "What is printed?", ch, val, why,
                    code=code, lang="java", tags=["arrays"])
        if p:
            out.append(p)


def f_array_algorithms(rng, out):
    for _ in range(46):
        n = rng.randint(5, 8)
        vals = [rng.randint(1, 60) for _ in range(n)]
        kind = rng.choice(["max", "sum_even", "count_gt", "avg_int", "min_index"])
        arr = ", ".join(str(v) for v in vals)
        if kind == "max":
            val = max(vals)
            code = (f"int[] arr = {{{arr}}};\nint best = arr[0];\n"
                    "for (int i = 1; i < arr.length; i++) {\n"
                    "    if (arr[i] > best) {\n        best = arr[i];\n    }\n}\n"
                    "System.out.println(best);")
            why = (f"Standard max scan seeded with arr[0]. The largest value in the "
                   f"array is {val}.")
            pool = [min(vals), vals[0], vals.index(max(vals))]
        elif kind == "sum_even":
            val = sum(v for v in vals if v % 2 == 0)
            code = (f"int[] arr = {{{arr}}};\nint sum = 0;\n"
                    "for (int v : arr) {\n    if (v % 2 == 0) {\n        sum += v;\n    }\n}\n"
                    "System.out.println(sum);")
            why = (f"Only the even values {[v for v in vals if v % 2 == 0]} are added, "
                   f"totalling {val}.")
            pool = [sum(vals), sum(v for v in vals if v % 2 == 1),
                    len([v for v in vals if v % 2 == 0])]
        elif kind == "count_gt":
            t = rng.randint(10, 40)
            val = len([v for v in vals if v > t])
            code = (f"int[] arr = {{{arr}}};\nint count = 0;\n"
                    "for (int v : arr) {\n"
                    f"    if (v > {t}) {{\n        count++;\n    }}\n}}\n"
                    "System.out.println(count);")
            why = (f"The values greater than {t} are "
                   f"{[v for v in vals if v > t]} — {val} of them.")
            pool = [len(vals) - val, val + 1, sum(v for v in vals if v > t)]
        elif kind == "avg_int":
            val = sum(vals) // len(vals)
            code = (f"int[] arr = {{{arr}}};\nint sum = 0;\n"
                    "for (int v : arr) {\n    sum += v;\n}\n"
                    "System.out.println(sum / arr.length);")
            why = (f"Sum is {sum(vals)}; `sum / arr.length` is **integer** division, "
                   f"so {sum(vals)} / {len(vals)} = {val}, discarding the remainder "
                   f"(the true mean is {sum(vals) / len(vals):.2f}).")
            pool = [round(sum(vals) / len(vals)), sum(vals), val + 1]
        else:
            val = vals.index(min(vals))
            code = (f"int[] arr = {{{arr}}};\nint idx = 0;\n"
                    "for (int i = 1; i < arr.length; i++) {\n"
                    "    if (arr[i] < arr[idx]) {\n        idx = i;\n    }\n}\n"
                    "System.out.println(idx);")
            why = (f"This tracks the **index** of the minimum, not the value. The "
                   f"smallest value {min(vals)} sits at index {val}.")
            pool = [min(vals), max(vals), len(vals) - 1]
        ch = [val] + numeric_distractors(val, rng, 3, pool)
        p = mcq(T, MEDIUM, "Array traversal algorithms", "What is printed?",
                ch, val, why, code=code, lang="java", tags=["arrays", "algorithms"])
        if p:
            out.append(p)


def f_2d(rng, out):
    for _ in range(40):
        r = rng.randint(2, 4)
        c = rng.randint(2, 4)
        g = [[rng.randint(1, 20) for _ in range(c)] for _ in range(r)]
        lit = "{" + ", ".join("{" + ", ".join(str(v) for v in row) + "}"
                              for row in g) + "}"
        kind = rng.choice(["element", "rowsum", "colsum", "diag", "dims"])
        if kind == "element":
            i = rng.randrange(r)
            j = rng.randrange(c)
            val = g[i][j]
            code = f"int[][] grid = {lit};\nSystem.out.println(grid[{i}][{j}]);"
            why = (f"`grid[{i}][{j}]` is row {i}, column {j} (both zero-based) = {val}.")
            pool = [g[j][i] if j < r and i < c else g[0][0], g[i][0], g[0][j]]
        elif kind == "rowsum":
            i = rng.randrange(r)
            val = sum(g[i])
            code = (f"int[][] grid = {lit};\nint sum = 0;\n"
                    f"for (int j = 0; j < grid[{i}].length; j++) {{\n"
                    f"    sum += grid[{i}][j];\n}}\nSystem.out.println(sum);")
            why = f"Summing row {i} ({g[i]}) gives {val}."
            pool = [sum(row[i] for row in g) if i < c else sum(g[0]),
                    sum(sum(row) for row in g), max(g[i])]
        elif kind == "colsum":
            j = rng.randrange(c)
            val = sum(row[j] for row in g)
            code = (f"int[][] grid = {lit};\nint sum = 0;\n"
                    "for (int i = 0; i < grid.length; i++) {\n"
                    f"    sum += grid[i][{j}];\n}}\nSystem.out.println(sum);")
            why = (f"Holding the column at {j} and varying the row sums "
                   f"{[row[j] for row in g]} = {val}.")
            pool = [sum(g[j]) if j < r else sum(g[0]),
                    sum(sum(row) for row in g), val + c]
        elif kind == "diag":
            k = min(r, c)
            val = sum(g[i][i] for i in range(k))
            code = (f"int[][] grid = {lit};\nint sum = 0;\n"
                    f"for (int i = 0; i < {k}; i++) {{\n"
                    "    sum += grid[i][i];\n}\nSystem.out.println(sum);")
            why = (f"The main diagonal is {[g[i][i] for i in range(k)]}, summing to {val}.")
            pool = [sum(g[i][k - 1 - i] for i in range(k)),
                    sum(sum(row) for row in g), g[0][0]]
        else:
            val = r
            code = f"int[][] grid = {lit};\nSystem.out.println(grid.length);"
            why = (f"For a 2D array, `grid.length` is the number of **rows** ({r}); "
                   f"`grid[0].length` would give the number of columns ({c}).")
            pool = [c, r * c, c - 1]
        ch = [val] + numeric_distractors(val, rng, 3, pool)
        p = mcq(T, MEDIUM, "2D arrays", "What is printed?", ch, val, why,
                code=code, lang="java", tags=["2D arrays"])
        if p:
            out.append(p)


def f_sorting_traces(rng, out):
    for _ in range(85):
        n = 6
        vals = [rng.randint(1, 60) for _ in range(n)]
        kind = rng.choice(["selection", "insertion", "bubble", "swap_count"])
        if kind == "selection":
            a = list(vals)
            passes = rng.randint(1, 3)
            for i in range(passes):
                mi = min(range(i, n), key=lambda k: a[k])
                a[i], a[mi] = a[mi], a[i]
            val = str(a)
            code = ("// selection sort, ascending\n"
                    "for (int i = 0; i < arr.length - 1; i++) {\n"
                    "    int min = i;\n"
                    "    for (int j = i + 1; j < arr.length; j++) {\n"
                    "        if (arr[j] < arr[min]) min = j;\n    }\n"
                    "    int t = arr[i]; arr[i] = arr[min]; arr[min] = t;\n}")
            prompt = (f"The array starts as `{vals}`. What does it look like after "
                      f"**{passes}** iteration(s) of the outer loop of selection sort?")
            why = (f"Each outer pass finds the smallest element in the unsorted suffix "
                   f"and swaps it into position i. After {passes} pass(es) the first "
                   f"{passes} slot(s) hold the {passes} smallest value(s): {val}.")
            pool = [str(sorted(vals)), str(vals),
                    str(sorted(vals[:passes]) + vals[passes:])]
        elif kind == "insertion":
            a = list(vals)
            passes = rng.randint(2, 3)
            for i in range(1, passes + 1):
                key = a[i]
                j = i - 1
                while j >= 0 and a[j] > key:
                    a[j + 1] = a[j]
                    j -= 1
                a[j + 1] = key
            val = str(a)
            code = ("// insertion sort, ascending\n"
                    "for (int i = 1; i < arr.length; i++) {\n"
                    "    int key = arr[i];\n    int j = i - 1;\n"
                    "    while (j >= 0 && arr[j] > key) {\n"
                    "        arr[j + 1] = arr[j];\n        j--;\n    }\n"
                    "    arr[j + 1] = key;\n}")
            prompt = (f"The array starts as `{vals}`. What does it look like after "
                      f"**{passes}** iteration(s) of the outer loop of insertion sort?")
            why = (f"After pass i the first i+1 elements are sorted *among themselves* "
                   f"while the rest are untouched. Here: {val}.")
            pool = [str(sorted(vals)), str(vals),
                    str(sorted(vals[:passes]) + vals[passes:])]
        elif kind == "bubble":
            a = list(vals)
            for j in range(n - 1):
                if a[j] > a[j + 1]:
                    a[j], a[j + 1] = a[j + 1], a[j]
            val = str(a)
            code = ("// one pass of bubble sort\n"
                    "for (int j = 0; j < arr.length - 1; j++) {\n"
                    "    if (arr[j] > arr[j + 1]) {\n"
                    "        int t = arr[j]; arr[j] = arr[j + 1]; arr[j + 1] = t;\n"
                    "    }\n}")
            prompt = (f"The array starts as `{vals}`. What is it after **one** complete "
                      f"pass of bubble sort?")
            why = (f"One pass bubbles the largest value ({max(vals)}) to the end, "
                   f"shifting others by one where swaps occurred: {val}.")
            pool = [str(sorted(vals)), str(vals), str(sorted(vals, reverse=True))]
        else:
            a = list(vals)
            swaps = 0
            for i in range(n - 1):
                mi = min(range(i, n), key=lambda k: a[k])
                if mi != i:
                    a[i], a[mi] = a[mi], a[i]
                    swaps += 1
            val = swaps
            code = ("for (int i = 0; i < arr.length - 1; i++) {\n"
                    "    int min = i;\n"
                    "    for (int j = i + 1; j < arr.length; j++) {\n"
                    "        if (arr[j] < arr[min]) min = j;\n    }\n"
                    "    if (min != i) {\n"
                    "        int t = arr[i]; arr[i] = arr[min]; arr[min] = t;\n"
                    "        swaps++;\n    }\n}")
            prompt = (f"Starting from `{vals}`, how many **swaps** does this selection "
                      f"sort perform?")
            why = (f"Selection sort does at most one swap per outer pass, and skips the "
                   f"swap when the minimum is already in place. Here {val} swap(s) occur.")
            ch = [val] + numeric_distractors(val, rng, 3, [n - 1, n, 0])
            p = mcq(T, HARD, "Sorting traces", prompt, ch, val, why,
                    code=code, lang="java", tags=["sorting"])
            if p:
                out.append(p)
            continue
        alt = list(vals)
        rng.shuffle(alt)
        pool.append(str(alt))
        p = mcq(T, HARD, "Sorting traces", prompt,
                [val] + str_distractors(val, rng, pool, 3), val, why,
                code=code, lang="java", tags=["sorting", "tracing"])
        if p:
            out.append(p)


def f_binary_search_steps(rng, out):
    for _ in range(70):
        n = rng.choice([8, 12, 16, 20])
        arr = sorted(rng.sample(range(1, 100), n))
        target = rng.choice(arr)
        lo, hi = 0, n - 1
        mids = []
        while lo <= hi:
            mid = (lo + hi) // 2
            mids.append(arr[mid])
            if arr[mid] == target:
                break
            elif arr[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        kind = rng.choice(["first_mid", "count", "sequence"])
        if kind == "first_mid":
            val = mids[0]
            why = (f"The first midpoint is index (0 + {n - 1}) / 2 = {(n - 1) // 2}, "
                   f"which holds {val}.")
            ch = [val] + numeric_distractors(val, rng, 3, [arr[0], arr[-1], target])
            prompt = (f"A binary search for **{target}** runs on the sorted array "
                      f"`{arr}`. Which value is examined **first**?")
        elif kind == "count":
            val = len(mids)
            why = (f"The midpoints examined are {mids}, so the search inspects {val} "
                   f"element(s) before finding {target}.")
            ch = [val] + numeric_distractors(val, rng, 3, [1, n, n // 2])
            prompt = (f"How many elements does a binary search examine while finding "
                      f"**{target}** in `{arr}`?")
        else:
            val = str(mids)
            why = (f"Each step halves the range: {' -> '.join(str(m) for m in mids)}.")
            pool = [str(mids[::-1]), str(mids[:-1]), str(arr[:len(mids)]),
                    str(sorted(mids))]
            prompt = (f"List, in order, the values examined by a binary search for "
                      f"**{target}** in `{arr}`.")
            p = mcq(T, HARD, "Binary search trace", prompt,
                    [val] + str_distractors(val, rng, pool, 3), val, why,
                    lang="java", tags=["searching", "binary search"])
            if p:
                out.append(p)
            continue
        p = mcq(T, MEDIUM, "Binary search trace", prompt, ch, val, why,
                lang="java", tags=["searching", "binary search"])
        if p:
            out.append(p)


def f_array_frq(rng, out):
    specs = [
        ("Array statistics", MEDIUM,
         "Write a Java method `range(int[] arr)` that returns the difference between the "
         "largest and smallest values in `arr`. Assume `arr` has at least one element.",
         "public static int range(int[] arr) {\n"
         "    int lo = arr[0];\n    int hi = arr[0];\n"
         "    for (int v : arr) {\n"
         "        if (v < lo) lo = v;\n        if (v > hi) hi = v;\n    }\n"
         "    return hi - lo;\n}", "java",
         "Track both extremes in a single pass. Seeding from `arr[0]` (rather than 0 or "
         "Integer.MAX_VALUE) keeps it correct for all-negative arrays.", ["arrays"]),
        ("Shift elements left", MEDIUM,
         "Write a Java method `shiftLeft(int[] arr)` that moves every element one slot "
         "left, wrapping the first element around to the end.",
         "public static void shiftLeft(int[] arr) {\n"
         "    if (arr.length == 0) return;\n"
         "    int first = arr[0];\n"
         "    for (int i = 0; i < arr.length - 1; i++) {\n"
         "        arr[i] = arr[i + 1];\n    }\n"
         "    arr[arr.length - 1] = first;\n}", "java",
         "Save the element you're about to overwrite **before** the loop. The loop stops "
         "at length - 2 so `arr[i + 1]` never goes out of bounds.", ["arrays", "in-place"]),
        ("Find all pairs", HARD,
         "Write a Python function `pairs_summing_to(nums, target)` returning the number "
         "of index pairs (i, j) with i < j and nums[i] + nums[j] == target.",
         "def pairs_summing_to(nums, target):\n    seen = {}\n    count = 0\n"
         "    for n in nums:\n"
         "        count += seen.get(target - n, 0)\n"
         "        seen[n] = seen.get(n, 0) + 1\n    return count", "python",
         "The hash-map approach is O(n) versus O(n^2) for the double loop. Counting the "
         "complement *before* inserting the current value is what enforces i < j and "
         "prevents pairing an element with itself.", ["arrays", "hashing"]),
        ("Rotate a 2D grid", HARD,
         "Write a Python function `rotate90(grid)` returning a new 2D list rotated 90 "
         "degrees clockwise.",
         "def rotate90(grid):\n    if not grid:\n        return []\n"
         "    rows, cols = len(grid), len(grid[0])\n"
         "    return [[grid[rows - 1 - r][c] for r in range(rows)]\n"
         "            for c in range(cols)]", "python",
         "A clockwise rotation is a transpose followed by reversing each row; doing both "
         "in one index expression avoids the intermediate list. Output dimensions are "
         "cols x rows.", ["2D arrays"]),
        ("Remove duplicates from a sorted array", HARD,
         "Write a Java method `removeDuplicates(int[] sorted)` that compacts the array in "
         "place so the first k slots hold the distinct values in order, and returns k.",
         "public static int removeDuplicates(int[] sorted) {\n"
         "    if (sorted.length == 0) return 0;\n"
         "    int k = 1;\n"
         "    for (int i = 1; i < sorted.length; i++) {\n"
         "        if (sorted[i] != sorted[k - 1]) {\n"
         "            sorted[k] = sorted[i];\n            k++;\n        }\n    }\n"
         "    return k;\n}", "java",
         "Two pointers: `i` reads, `k` writes. Because the input is sorted, duplicates are "
         "adjacent, so comparing against `sorted[k - 1]` is enough. O(n) time, O(1) space.",
         ["arrays", "two pointers"]),
    ]
    for title, diff, prompt, sol, lang, expl, tags in specs:
        p = frq(T, diff, title, prompt, sol, lang, expl, tags=tags)
        if p:
            out.append(p)


FAMILIES = [f_indexing, f_array_algorithms, f_2d, f_sorting_traces,
            f_binary_search_steps, f_array_frq]


def generate(rng):
    out = []
    for fam in FAMILIES:
        fam(rng, out)
    return out
