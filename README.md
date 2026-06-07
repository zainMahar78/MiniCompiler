# Pascal Mini Compiler  –  CS-471L
## University of Engineering and Technology, Lahore

---

## What is this project?

This is a **Mini Compiler** for a subset of the Pascal programming language.
A compiler reads source code (Pascal programs) and checks whether they are
written correctly (valid grammar, declared variables, etc.).

This compiler is broken into **6 modules**, each in its own file:

| File | Module | What it does |
|------|--------|--------------|
| `grammar.py` | Grammar | Shared Pascal grammar rules, token types, FIRST/FOLLOW sets |
| `lexer.py` | Lexical Analyzer | Reads source code, produces tokens |
| `error_handler.py` | Error Handler | Collects and reports errors |
| `symbol_table.py` | Symbol Table | Stores variable names and their types |
| `rd_parser.py` | Recursive Descent Parser | Parses using recursive functions |
| `ll1_parser.py` | LL(1) Predictive Parser | Parses using a table + explicit stack |
| `lr_parser.py` | LR Parser (SLR1) | Parses using shift-reduce algorithm |
| `compiler.py` | **Main Driver** | Links all modules together |

---

## Requirements

- **Python 3** (version 3.8 or newer)
- No external libraries needed — uses only Python's built-in modules

### Check if Python is installed:
```
python3 --version
```

---

## Folder Structure

```
mini_compiler/
├── src/                  ← All Python source code
│   ├── grammar.py        ← Grammar rules (shared)
│   ├── lexer.py          ← Lexical analyzer
│   ├── error_handler.py  ← Error reporting
│   ├── symbol_table.py   ← Symbol table
│   ├── rd_parser.py      ← Recursive descent parser
│   ├── ll1_parser.py     ← LL(1) predictive parser
│   ├── lr_parser.py      ← LR (SLR1) parser
│   └── compiler.py       ← Main entry point
├── test/                 ← Sample Pascal programs
│   ├── test1_basic.pas
│   ├── test2_control.pas
│   ├── test3_types.pas
│   └── test4_errors.pas
├── output/               ← Outputs are saved here
├── docs/                 ← Project report (add your report here)
├── Makefile              ← Automates running commands
└── README.md             ← This file
```

---

## How to Run

### Option 1: Using Make (Recommended — easiest)

Open a terminal in the `mini_compiler/` folder, then type:

```bash
# Run all test programs through all modules:
make

# Run only test 1:
make test1

# Run only the lexer stage:
make lexer

# Run only the recursive descent parser:
make rd

# Run only the LL(1) parser:
make ll1

# Run only the LR parser:
make lr

# Run on your own file:
make run FILE=test/myprogram.pas

# Delete all output files:
make clean
```

Results are saved in the `output/` folder as `.txt` files.

---

### Option 2: Using Python directly (no Make needed)

Open a terminal, go into the `src/` folder:

```bash
cd src
```

Then run:

```bash
# Run all modules on a test file:
python3 compiler.py ../test/test1_basic.pas --all

# Run only the lexer:
python3 compiler.py ../test/test1_basic.pas --lexer

# Run only the recursive descent parser:
python3 compiler.py ../test/test1_basic.pas --rd

# Run only the LL(1) parser:
python3 compiler.py ../test/test1_basic.pas --ll1

# Run only the LR parser:
python3 compiler.py ../test/test1_basic.pas --lr
```

Or run each module individually:
```bash
python3 lexer.py         ../test/test1_basic.pas
python3 rd_parser.py     ../test/test1_basic.pas
python3 ll1_parser.py    ../test/test1_basic.pas
python3 lr_parser.py     ../test/test1_basic.pas
python3 symbol_table.py  # shows a built-in demo
```

---

## What does each module output?

### Lexer
Prints the **token stream** — every word/symbol found in the source code,
with its type, line number, and column number.

### Recursive Descent Parser
Parses the source code using one function per grammar rule.
Reports syntax errors. Fills the symbol table with declared variables.

### LL(1) Parser
First prints the complete **LL(1) parsing table**.
Then parses the source using a stack (no recursion).
Shows a step-by-step trace of the stack and input.

### LR Parser
First prints the **Action** and **Goto** tables.
Then parses using shift-reduce.
Shows a step-by-step trace of states, symbols, and actions.

### Symbol Table
Printed after the RD parser pass.
Shows all declared variables with their name, kind, type, scope, and line.

### Error Handler
At the end of each parser, a **summary** of all detected errors is printed
with line numbers and column numbers.

---

## Pascal Grammar Used (BNF)

```
program       → PROGRAM ID ; block .
block         → declarations compound_stmt
declarations  → VAR var_list | ε
var_list      → var_decl var_list | ε
var_decl      → id_list : type ;
id_list       → ID { , ID }
type          → integer | real | boolean | char
compound_stmt → BEGIN stmt_list END
stmt_list     → statement { ; statement }
statement     → assign_stmt | if_stmt | while_stmt
              | compound_stmt | writeln_stmt | readln_stmt | ε
assign_stmt   → ID := expr
if_stmt       → IF condition THEN statement [ ELSE statement ]
while_stmt    → WHILE condition DO statement
writeln_stmt  → WRITELN ( expr )
readln_stmt   → READLN ( ID )
condition     → expr rel_op expr
rel_op        → = | <> | < | > | <= | >=
expr          → term { (+|-) term }
term          → factor { (*|/) factor }
factor        → ID | NUMBER | ( expr ) | TRUE | FALSE
```

---


## How the Modules are Linked

```
compiler.py  (main driver)
    │
    ├── creates  Lexer (lexer.py)
    │               └── uses  DoubleBuffer
    │               └── uses  grammar.py (TokenType, KEYWORDS)
    │
    ├── creates  ErrorHandler (error_handler.py)
    │
    ├── creates  SymbolTable (symbol_table.py)
    │
    ├── passes Lexer + ErrorHandler + SymbolTable → RDParser
    ├── passes Lexer + ErrorHandler               → LL1Parser
    └── passes Lexer + ErrorHandler               → LRParser
```

Every parser receives the **same ErrorHandler** so all errors from all passes
can be seen together.

---

*End of README*
