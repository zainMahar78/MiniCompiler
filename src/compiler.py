# -*- coding: utf-8 -*-
"""
compiler.py  -  Mini Compiler Driver (Main Entry Point)
"""

import sys
import os

# Force UTF-8 output on Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(__file__))

from lexer         import Lexer, run_lexer
from error_handler import ErrorHandler
from symbol_table  import SymbolTable
from rd_parser     import RDParser, print_ast
from ll1_parser    import LL1ParserWithRecovery, print_ll1_table
from lr_parser     import LRParser, print_lr_tables


def compile_source(source, mode='all'):

    print("\n" + "=" * 60)
    print("  PASCAL MINI COMPILER  --  CS-471L")
    print("=" * 60)

    # Stage 1: Lexer
    if mode in ('all', 'lexer', 'rd', 'll1', 'lr', 'ast'):
        run_lexer(source, print_output=True)

    if mode == 'lexer':
        return

    # Stage 2: Recursive Descent Parser + AST
    if mode in ('all', 'rd', 'ast'):
        eh2  = ErrorHandler()
        st2  = SymbolTable()
        lx2  = Lexer(source)
        rd   = RDParser(lx2, eh2, st2)
        tree = rd.parse()
        print_ast(tree)
        st2.dump()
        eh2.print_summary()

    if mode == 'ast':
        return

    # Stage 3: LL(1) Parser with phrase-level recovery
    if mode in ('all', 'll1'):
        eh3 = ErrorHandler()
        lx3 = Lexer(source)
        print_ll1_table()
        ll1 = LL1ParserWithRecovery(lx3, eh3)
        ll1.parse(print_trace=True)
        eh3.print_summary()

    # Stage 4: LR Parser
    if mode in ('all', 'lr'):
        eh4 = ErrorHandler()
        lx4 = Lexer(source)
        print_lr_tables()
        lr  = LRParser(lx4, eh4)
        lr.parse(print_trace=True)
        eh4.print_summary()

    # Stage 5: YACC comparison
    if mode in ('all', 'yacc'):
        try:
            from yacc_compare import compare_tables
            compare_tables()
        except Exception as e:
            print(f"  YACC comparison skipped: {e}")

    print("=" * 60)
    print("  Compilation pipeline complete.")
    print("=" * 60 + "\n")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    source_file = sys.argv[1]
    mode = 'all'
    if len(sys.argv) >= 3:
        flag = sys.argv[2].lstrip('-').lower()
        if flag in ('all','lexer','rd','ll1','lr','yacc','ast'):
            mode = flag

    if not os.path.isfile(source_file):
        print(f"Error: file not found: {source_file}")
        sys.exit(1)

    with open(source_file) as f:
        source = f.read()

    compile_source(source, mode)


if __name__ == '__main__':
    main()