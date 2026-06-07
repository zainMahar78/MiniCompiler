"""
rd_parser.py  -  Recursive Descent Parser (Lab 4)
==================================================
NEW in this version:
  1. Builds a full AST while parsing
  2. Phrase-level error recovery (insert/replace/delete tokens)
  3. Panic-mode recovery as fallback
"""

from grammar import TokenType
from error_handler import ErrorHandler
from symbol_table  import SymbolTable
from ast_nodes import (
    ProgramNode, BlockNode, DeclarationsNode, VarDeclNode,
    CompoundStmtNode, AssignNode, IfNode, WhileNode,
    WriteNode, ReadNode, ConditionNode, BinOpNode,
    IdentNode, NumberNode, BoolNode, ThenNode, ElseNode, DoNode
)


# Tokens that start a statement - used for phrase-level sync
STMT_FIRST   = {TokenType.ID, TokenType.IF, TokenType.WHILE,
                TokenType.BEGIN, TokenType.WRITELN, TokenType.READLN}
STMT_FOLLOW  = {TokenType.SEMICOLON, TokenType.END, TokenType.ELSE, TokenType.EOF}
TYPE_TOKENS  = {TokenType.INTEGER, TokenType.REAL, TokenType.BOOLEAN, TokenType.CHAR}


class RDParser:
    def __init__(self, lexer, error_handler: ErrorHandler, symbol_table: SymbolTable):
        self._lexer   = lexer
        self._errors  = error_handler
        self._st      = symbol_table
        self._current = None
        self._advance()

    # ── Token helpers ─────────────────────────────

    def _advance(self):
        prev = self._current
        self._current = self._lexer.next_token()
        return prev

    def _peek(self):
        return self._current

    def _match(self, expected_type: str):
        tok = self._current
        if tok.type == expected_type:
            self._advance()
            return tok
        # ── Phrase-level recovery ──────────────────
        # Strategy 1: INSERTION - if next token is what we need, just pretend
        #   we inserted the missing token and continue without advancing.
        #   Example: missing ';' before END -> insert it.
        self._errors.syntax_error(
            tok.line, tok.col,
            f"Expected '{expected_type}' but found '{tok.lexeme}' "
            f"({tok.type})  [phrase-level: inserted '{expected_type}']"
        )
        # Do NOT advance - insertion means we keep current token and
        # return a synthetic one so the parser can continue normally.
        from lexer import Token
        synthetic = Token(expected_type, f'<inserted:{expected_type}>',
                          tok.line, tok.col)
        return synthetic

    def _match_or_skip(self, expected_type: str):
        """
        Phrase-level recovery Strategy 2: DELETION.
        If current token is wrong but the NEXT token is what we want,
        delete (skip) the current token.
        Example: extra semicolon before END.
        """
        tok = self._current
        if tok.type == expected_type:
            self._advance()
            return tok
        # peek one ahead
        next_tok = self._lexer.peek_token()
        if next_tok.type == expected_type:
            self._errors.syntax_error(
                tok.line, tok.col,
                f"Unexpected '{tok.lexeme}' ({tok.type}) deleted  "
                f"[phrase-level: deleted extra token]"
            )
            self._advance()   # delete wrong token
            self._advance()   # consume the correct one
            return next_tok
        return self._match(expected_type)   # fall back to insertion

    def _sync_to(self, sync_set: set):
        """
        Panic-mode: skip tokens until one in sync_set is found.
        Used when phrase-level cannot recover cleanly.
        """
        while self._current.type not in sync_set and \
              self._current.type != TokenType.EOF:
            self._advance()

    # ── Entry point ───────────────────────────────

    def parse(self):
        print("\n" + "=" * 55)
        print("  RECURSIVE DESCENT PARSER")
        print("=" * 55)
        tree = self._parse_program()
        if not self._errors.has_errors():
            print("  Parse successful (no syntax errors).")
        print("=" * 55 + "\n")
        return tree

    # ── Grammar rules (return AST node) ──────────

    def _parse_program(self):
        # program -> PROGRAM ID ; block .
        node = ProgramNode("?")
        self._match(TokenType.PROGRAM)
        name_tok = self._match(TokenType.ID)
        node.label = f"Program: {name_tok.lexeme}"
        self._st.insert(name_tok.lexeme, 'program', 'none', name_tok.line)
        self._match_or_skip(TokenType.SEMICOLON)
        node.add(self._parse_block())
        self._match(TokenType.DOT)
        return node

    def _parse_block(self):
        node = BlockNode()
        node.add(self._parse_declarations())
        node.add(self._parse_compound_stmt())
        return node

    def _parse_declarations(self):
        node = DeclarationsNode()
        if self._peek().type == TokenType.VAR:
            self._match(TokenType.VAR)
            while self._peek().type == TokenType.ID:
                for vnode in self._parse_var_decl():
                    node.add(vnode)
        return node if node.children else None

    def _parse_var_decl(self):
        # var_decl -> id_list : type ;
        names    = self._parse_id_list()
        self._match(TokenType.COLON)
        type_tok = self._parse_type()
        self._match_or_skip(TokenType.SEMICOLON)
        nodes = []
        for (name, line) in names:
            if not self._st.insert(name, 'variable',
                                   type_tok.lexeme.lower(), line):
                self._errors.semantic_error(
                    line, 0,
                    f"Variable '{name}' already declared in this scope")
            else:
                nodes.append(VarDeclNode(name, type_tok.lexeme.lower(), line))
        return nodes

    def _parse_id_list(self):
        names = []
        tok   = self._match(TokenType.ID)
        names.append((tok.lexeme, tok.line))
        while self._peek().type == TokenType.COMMA:
            self._match(TokenType.COMMA)
            tok = self._match(TokenType.ID)
            names.append((tok.lexeme, tok.line))
        return names

    def _parse_type(self):
        tok = self._peek()
        if tok.type in TYPE_TOKENS:
            self._advance()
            return tok
        # Phrase-level: substitute INTEGER as default type
        self._errors.syntax_error(
            tok.line, tok.col,
            f"Expected a type but found '{tok.lexeme}'  "
            f"[phrase-level: substituted 'integer']"
        )
        from lexer import Token
        return Token(TokenType.INTEGER, 'integer', tok.line, tok.col)

    def _parse_compound_stmt(self):
        node = CompoundStmtNode()
        self._st.enter_scope()
        self._match(TokenType.BEGIN)
        self._parse_stmt_list(node)
        self._match_or_skip(TokenType.END)
        self._st.exit_scope()
        return node

    def _parse_stmt_list(self, parent):
        stmt = self._parse_statement()
        if stmt:
            parent.add(stmt)
        while self._peek().type == TokenType.SEMICOLON:
            self._match(TokenType.SEMICOLON)
            if self._peek().type == TokenType.END:
                break
            stmt = self._parse_statement()
            if stmt:
                parent.add(stmt)

    def _parse_statement(self):
        tok = self._peek()
        if tok.type == TokenType.ID:
            return self._parse_assign_stmt()
        elif tok.type == TokenType.IF:
            return self._parse_if_stmt()
        elif tok.type == TokenType.WHILE:
            return self._parse_while_stmt()
        elif tok.type == TokenType.BEGIN:
            return self._parse_compound_stmt()
        elif tok.type == TokenType.WRITELN:
            return self._parse_write_stmt()
        elif tok.type == TokenType.READLN:
            return self._parse_read_stmt()
        elif tok.type in STMT_FOLLOW:
            return None   # epsilon
        else:
            # Panic-mode: unexpected token - sync to statement boundary
            self._errors.syntax_error(
                tok.line, tok.col,
                f"Unexpected token '{tok.lexeme}' in statement  "
                f"[panic: skipping to next statement]"
            )
            self._sync_to(STMT_FIRST | STMT_FOLLOW)
            return None

    def _parse_assign_stmt(self):
        tok  = self._match(TokenType.ID)
        node = AssignNode(tok.lexeme, tok.line)
        sym  = self._st.lookup(tok.lexeme)
        if sym is None:
            self._errors.semantic_error(
                tok.line, tok.col,
                f"Undeclared variable '{tok.lexeme}'")
        self._match(TokenType.ASSIGN)
        node.add(self._parse_expr())
        return node

    def _parse_if_stmt(self):
        tok  = self._match(TokenType.IF)
        node = IfNode(tok.line)
        cond = self._parse_condition()
        self._match(TokenType.THEN)
        then_node = ThenNode()
        then_node.add(self._parse_statement())
        node.add(cond)
        node.add(then_node)
        if self._peek().type == TokenType.ELSE:
            self._match(TokenType.ELSE)
            else_node = ElseNode()
            else_node.add(self._parse_statement())
            node.add(else_node)
        return node

    def _parse_while_stmt(self):
        tok  = self._match(TokenType.WHILE)
        node = WhileNode(tok.line)
        cond = self._parse_condition()
        self._match(TokenType.DO)
        do_node = DoNode()
        do_node.add(self._parse_statement())
        node.add(cond)
        node.add(do_node)
        return node

    def _parse_write_stmt(self):
        tok  = self._match(TokenType.WRITELN)
        node = WriteNode(tok.line)
        self._match(TokenType.LPAREN)
        node.add(self._parse_expr())
        self._match(TokenType.RPAREN)
        return node

    def _parse_read_stmt(self):
        self._match(TokenType.READLN)
        self._match(TokenType.LPAREN)
        tok  = self._match(TokenType.ID)
        node = ReadNode(tok.lexeme, tok.line)
        sym  = self._st.lookup(tok.lexeme)
        if sym is None:
            self._errors.semantic_error(
                tok.line, tok.col,
                f"Undeclared variable '{tok.lexeme}'")
        self._match(TokenType.RPAREN)
        return node

    def _parse_condition(self):
        left  = self._parse_expr()
        op    = self._parse_rel_op()
        right = self._parse_expr()
        node  = ConditionNode(op)
        node.add(left)
        node.add(right)
        return node

    def _parse_rel_op(self):
        tok = self._peek()
        rel_ops = {TokenType.EQ, TokenType.NEQ, TokenType.LT,
                   TokenType.GT, TokenType.LE,  TokenType.GE}
        if tok.type in rel_ops:
            self._advance()
            return tok.lexeme
        # Phrase-level: insert '='
        self._errors.syntax_error(
            tok.line, tok.col,
            f"Expected relational operator but found '{tok.lexeme}'  "
            f"[phrase-level: inserted '=']"
        )
        return '='

    def _parse_expr(self):
        node = self._parse_term()
        while self._peek().type in (TokenType.PLUS, TokenType.MINUS):
            op   = self._advance().type
            right= self._parse_term()
            bop  = BinOpNode('+' if op == TokenType.PLUS else '-')
            bop.add(node)
            bop.add(right)
            node = bop
        return node

    def _parse_term(self):
        node = self._parse_factor()
        while self._peek().type in (TokenType.STAR, TokenType.SLASH):
            op   = self._advance().type
            right= self._parse_factor()
            bop  = BinOpNode('*' if op == TokenType.STAR else '/')
            bop.add(node)
            bop.add(right)
            node = bop
        return node

    def _parse_factor(self):
        tok = self._peek()
        if tok.type == TokenType.ID:
            self._advance()
            sym = self._st.lookup(tok.lexeme)
            if sym is None:
                self._errors.semantic_error(
                    tok.line, tok.col,
                    f"Undeclared variable '{tok.lexeme}'")
            return IdentNode(tok.lexeme, tok.line)
        elif tok.type in (TokenType.NUMBER, TokenType.REAL_NUM):
            self._advance()
            return NumberNode(tok.lexeme)
        elif tok.type == TokenType.LPAREN:
            self._match(TokenType.LPAREN)
            node = self._parse_expr()
            self._match(TokenType.RPAREN)
            return node
        elif tok.type in (TokenType.TRUE, TokenType.FALSE):
            self._advance()
            return BoolNode(tok.lexeme)
        else:
            # Phrase-level: insert a dummy number 0
            self._errors.syntax_error(
                tok.line, tok.col,
                f"Unexpected '{tok.lexeme}' in expression  "
                f"[phrase-level: inserted '0']"
            )
            return NumberNode('0')


# ── AST Printer ───────────────────────────────

def print_ast(tree):
    if tree is None:
        print("  (empty AST)")
        return
    print("\n" + "=" * 55)
    print("  ABSTRACT SYNTAX TREE")
    print("=" * 55)
    # Print using ASCII so Windows terminals don't break
    lines = tree.tree_string("", True)
    for line in lines:
        print("  " + line)
    print("=" * 55 + "\n")


if __name__ == '__main__':
    import sys, os
    sys.path.insert(0, os.path.dirname(__file__))
    from lexer import Lexer
    if len(sys.argv) < 2:
        print("Usage: python rd_parser.py <source_file>")
        sys.exit(1)
    with open(sys.argv[1]) as f:
        src = f.read()
    eh   = ErrorHandler()
    st   = SymbolTable()
    lx   = Lexer(src)
    parser = RDParser(lx, eh, st)
    tree   = parser.parse()
    print_ast(tree)
    st.dump()
    eh.print_summary()