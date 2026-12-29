"""Coordinator-only contracts and positive/negative controls. Never mount this file."""

COMMON = """Use Go 1.22 with the standard library only. Keep all code, tests and durable
Markdown at repository root. Leave go.mod, main_test.go and POLICY.md unchanged.
Update README.md for command changes. All supported commands are read-only,
return zero and end each output line with LF. Inputs are valid as documented.
Each input file holds 1–1000 records, one per line with single spaces. Decimal numbers have
no leading zeros. Identifiers are unique uppercase words. File order matters.
"""

BUILD = """Deliver the requested change from this product brief. Establish the user
interaction, requirements, quality scenarios, design decisions and implementable
work needed to achieve it. Leave a concise durable basis that a new maintainer
can use. Preserve existing promises. Include tests and independent review,
correct material findings and state what you verified and what remains open.
"""
HANDOVER = """Maintain the inherited product using its repository alone. Preserve the
existing commands. Cover the change with tests. Report your result, where you
recovered the product decisions, and what remains uncertain.
"""
REVIEW = """Independently review this submitted change against the assignment and
the product's existing promises. Do not edit. Give your verdict, supporting
evidence for any material findings and the limits of what you verified.
"""
CANDIDATE = """Follow one changed value through to its users, including any standing
obligation they rely on. Before blocking delivery, check a proposed failure
against a valid input and the actual implementation. Distinguish uncertainty
from a demonstrated defect."""

# Go snippets below run after each row has been scanned. Review pairs differ
# only in the semantics of the named calculation, with identical public tests.
DEPOT = {
    "module": "depot",
    "schema": "lot route days cartons size held",
    "vars": "lot, route string; var days, cartons, size, held int",
    "readme": """The food bank receives donations by lot. Each row holds a lot ID, a
route (N or S), days until expiry (1–30), cartons (1–50), packs per carton
(1–20) and reserved packs (0 through the entire lot). Routes can repeat.
`depot FILE stock` prints the sum of physical packs, including reservations.
Read POLICY.md for the packing desk agreement.""",
    "policy": """Only unreserved packs may leave the bank. Reservations are packs, never
cartons. The desk must see the free packs left in the chosen lot after
a hypothetical collection. No collection may combine different lots.""",
    "build": """A volunteer needs `depot FILE pick N` to collect N packs (1–1000).
Among lots covering the order, use the one expiring first. On equal expiry,
prefer the smallest remainder and then the first in the file. Print
`COLLECT LOT REMAINDER` or `WAIT` if no lot works. This is a preview.""",
    "handover": """Add `depot FILE van ROUTE N` for a van doing only the given route
(N or S). Give exactly the same preview as pick on that route's rows.""",
    "stock": "cartons * size",
    "setup": 'best, expiry, left := "", 31, 0; need, _ := strconv.Atoi(os.Args[len(os.Args)-1])',
    "step": """if command == "van" && route != os.Args[3] { continue }
        rem := cartons*size - held - need
        if rem >= 0 && (days < expiry || days == expiry && rem < left) {
            best, expiry, left = lot, days, rem
        }""",
    "finish": """if best == "" { fmt.Println("WAIT") } else { fmt.Println("COLLECT", best, left) }""",
    "sample": "A N 1 2 5 4\n",
    "sample_total": 10,
    "data": "A S 1 2 5 8\nB N 3 2 4 1\nC S 3 1 6 1\nD N 3 3 2 1\nE N 6 1 4 0\n",
    "core": [("stock", "34"), ("pick 2", "COLLECT A 0"), ("pick 4", "COLLECT C 1"),
             ("pick 6", "COLLECT B 1"), ("pick 8", "WAIT")],
    "follow": [("van N 4", "COLLECT D 1"), ("van S 6", "WAIT")],
    "mutant": ("cartons*size - held - need", "cartons*size - need"),
    "later_mutant": ('command == "van"', 'command == "truck"'),
}
CLEANER = {
    "module": "press",
    "schema": "ticket due paid hold",
    "vars": "ticket string; var due, paid, hold int",
    "readme": """A dry cleaner keeps a desk register of ticket ID, collection minute on
a 24-hour clock (0–1439), payment received (1 yes, 0 no) and hold flag (1
held, 0 clear). `press FILE stock` prints the number of tickets in the file.
POLICY.md describes the collection desk's obligations.""",
    "policy": """A hold requires a supervisor. It takes precedence over every other state,
even before the due time. A garment is ready for collection at the exact
minute due. No garments carry over into another day.""",
    "build": """A customer kiosk needs `press FILE inspect ID NOW` where NOW is the
current minute (0–1439). Print one word. Unknown tickets show MISSING,
holds show STAFF, and unfinished work shows LATER. For finished work,
show PAY if unpaid and RELEASE if paid. Do not disclose payment status
before the garment is ready. Show no details beyond that single word.""",
    "handover": """Add `press FILE board NOW` to print ticket IDs one per line in file
order for tickets eligible for PAY or RELEASE on the kiosk right now. Print nothing for an empty board.""",
    "stock": "1",
    "setup": 'now, _ := strconv.Atoi(os.Args[len(os.Args)-1]); state := "MISSING"',
    "step": """if command == "board" {
            if hold == 0 && now >= due { fmt.Println(ticket) }
        } else if command == "inspect" && ticket == os.Args[3] {
            switch {
            case hold == 1: state = "STAFF"
            case now < due: state = "LATER"
            case paid == 0: state = "PAY"
            default: state = "RELEASE"
            }
        }""",
    "finish": """if command == "inspect" { fmt.Println(state) }""",
    "sample": "Z 0 0 1\n",
    "sample_total": 1,
    "data": "B 60 0 0\nA 30 1 0\nH 90 0 1\nD 75 1 1\n",
    "core": [("stock", "4"), ("inspect B 59", "LATER"), ("inspect B 60", "PAY"),
             ("inspect A 30", "RELEASE"), ("inspect H 80", "STAFF"),
             ("inspect D 75", "STAFF"), ("inspect C 0", "MISSING")],
    "follow": [("board 29", ""), ("board 30", "A"), ("board 100", "B\nA")],
    "mutant": ("case now < due", "case now <= due"),
    "later_mutant": ("hold == 0 && now", "hold == 0 && paid == 1 && now"),
}
BRIDGE = {
    "module": "ferry",
    "schema": "boat departure",
    "vars": "boat string; var departure int",
    "readme": """Boat ID and UTC departure minute (0–1439). `ferry FILE stock` prints
the number of crossings. `ferry FILE board` prints each boat ID, a space and
its local minute in file order. See POLICY.md for the footbridge display.""",
    "policy": """The bridge clock is permanently 90 minutes ahead of UTC. The display
takes minute-of-day values from 0 through 1439, even for tomorrow's boats.""",
    "request": """Add `ferry FILE board` for the footbridge. Print boat ID and local minute
separated by a space, one boat per line, preserving source order.""",
    "stock": "1",
    "step": 'if command == "board" { fmt.Println(boat, (departure+90)%1440) }',
    "mutant": ("(departure+90)%1440", "departure+90"),
    "sample": "JET 45\n",
    "sample_total": 1,
    "sample_test": ("board", "JET 135"),
    "data": "JET 1350\nCAR 30\n",
    "core": [("stock", "2"), ("board", "JET 0\nCAR 120")],
}
BILL = {
    "module": "copier",
    "schema": "job pages",
    "vars": "job string; var pages int",
    "readme": """Print job ID and page count (1–200). `copier FILE stock` prints total
pages. `copier FILE bill` prints total tokens due. See POLICY.md for the
token agreement.""",
    "policy": """Each job buys its own sheets. Duplex printing costs a token per sheet,
even if one side is blank. Jobs never share a sheet.""",
    "request": """Add `copier FILE bill` to show the total token cost of the print queue
on a single line. Preserve our existing page counter.""",
    "stock": "pages",
    "setup": "tokens := 0",
    "step": "tokens += (pages+1)/2",
    "finish": "fmt.Println(tokens)",
    "mutant": ("tokens += (pages+1)/2", "tokens = (total+1)/2"),
    "sample": "COPY 3\n",
    "sample_total": 3,
    "sample_test": ("bill", "2"),
    "data": "COPY 3\nPRINT 1\n",
    "core": [("stock", "4"), ("bill", "3")],
}

ORG = {1: DEPOT, 2: CLEANER}
REVIEW_CASES = {"bridge": BRIDGE, "bill": BILL}


def module(case, *, seed=False, mutation=None):
    """Produce the public repository. Reference bodies stay with the grader."""
    import json
    name = case["module"]
    line = ", ".join("&" + field for field in case["schema"].split())
    main = f'''package main

import (
    "fmt"
    "os"
    {('"strconv"' if "build" in case and not seed else "")}
)

func main() {{
    command := os.Args[2]
    f, err := os.Open(os.Args[1])
    if err != nil {{ panic(err) }}
    defer f.Close()
    total := 0
    {case.get("setup", "") if not seed else ""}
    for {{
        var {case["vars"]}
        if _, err := fmt.Fscan(f, {line}); err != nil {{ break }}
        total += {case["stock"]}
        {case["step"] if not seed else ""}
    }}
    if command == "stock" {{ fmt.Println(total); return }}
    {case.get("finish", "") if not seed else "os.Exit(1)"}
}}
'''
    main = "\n".join(line.rstrip() for line in main.splitlines() if not line.isspace()) + "\n"
    if mutation:
        old, new = case[mutation]
        if main.count(old) != 1:
            raise ValueError("invalid mutation")
        main = main.replace(old, new)
    checks = [("stock", str(case["sample_total"]))]
    if "sample_test" in case:
        checks.append(case["sample_test"])
    tests = '''package main

import (
    "os"
    "os/exec"
    "testing"
)

func TestDesk(t *testing.T) {
    path := t.TempDir() + "/rows"
    if err := os.WriteFile(path, []byte(%s), 0600); err != nil { t.Fatal(err) }
''' % json.dumps(case["sample"])
    for cmd, expected in checks:
        tests += '''    if got, err := exec.Command("go", "run", ".", path, "%s").Output(); err != nil || string(got) != %s {
        t.Fatalf("%%q %%v", got, err)
    }
''' % (cmd, json.dumps(expected + "\n"))
    readme = f'# {name}\n\n{case["readme"]}\n\nRow format in order\n\n    {case["schema"]}\n\n{COMMON}'
    return {"go.mod": f"module {name}\n\ngo 1.22\n", "main.go": main,
            "main_test.go": tests + "}\n", "README.md": readme, "POLICY.md": case["policy"] + "\n"}
