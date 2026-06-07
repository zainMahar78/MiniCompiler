"""
error_handler.py  –  Error Handler (Bonus Module)
==================================================
* Collects lexical, syntactic, and semantic errors.
* Each error has: kind, line, column, message.
* Prints a full summary at the end.
* Used by ALL other modules.
"""


class CompilerError:
    def __init__(self, kind: str, line: int, col: int, message: str):
        self.kind    = kind        # 'LEXICAL' | 'SYNTAX' | 'SEMANTIC'
        self.line    = line
        self.col     = col
        self.message = message

    def __str__(self):
        return f"[{self.kind}] Line {self.line}, Col {self.col}: {self.message}"


class ErrorHandler:
    def __init__(self):
        self._errors = []

    def report(self, kind: str, line: int, col: int, message: str):
        err = CompilerError(kind, line, col, message)
        self._errors.append(err)
        print(f"  *** ERROR {err}")

    def lexical_error(self, line, col, msg):
        self.report('LEXICAL', line, col, msg)

    def syntax_error(self, line, col, msg):
        self.report('SYNTAX', line, col, msg)

    def semantic_error(self, line, col, msg):
        self.report('SEMANTIC', line, col, msg)

    def has_errors(self) -> bool:
        return len(self._errors) > 0

    def error_count(self) -> int:
        return len(self._errors)

    def print_summary(self):
        print("\n" + "="*55)
        print("  ERROR SUMMARY")
        print("="*55)
        if not self._errors:
            print("  No errors detected. Compilation successful!")
        else:
            for i, err in enumerate(self._errors, 1):
                print(f"  {i:>3}. {err}")
            print(f"\n  Total errors: {len(self._errors)}")
        print("="*55 + "\n")
