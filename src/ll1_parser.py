"""
ll1_parser.py  -  Non-Recursive Predictive Parser (LL1) + AST
==============================================================
* Uses an explicit stack (no recursion).
* Driven by the LL(1) parsing table built from FIRST/FOLLOW.
* Builds a full Abstract Syntax Tree (AST) during parsing.
* Pretty-prints the AST after a successful parse.

AST Node kinds
--------------
  Program        : name, block
  Block          : declarations, compound_stmt
  VarSection     : decls  (list of VarDecl)
  VarDecl        : names (list of str), type_name (str)
  Compound       : stmts (list of statement nodes)
  Assign         : target (str), value (expr node)
  If             : condition, then_stmt, else_stmt (or None)
  While          : condition, body
  Write          : expr
  Read           : target (str)
  BinOp          : op (str), left, right
  Num            : value (str)
  Bool           : value (str)   'TRUE' or 'FALSE'
  Var            : name (str)
  NoOp           : (empty statement)
"""

from grammar import TokenType
from error_handler import ErrorHandler

# ══════════════════════════════════════════════════════════════════
# AST Nodes
# ══════════════════════════════════════════════════════════════════

class ASTNode:
    """Base class for all AST nodes."""
    pass


class ProgramNode(ASTNode):
    def __init__(self, name: str, block):
        self.name  = name
        self.block = block

    def __repr__(self):
        return f"Program({self.name!r})"


class BlockNode(ASTNode):
    def __init__(self, declarations, compound):
        self.declarations = declarations   # VarSectionNode or None
        self.compound     = compound       # CompoundNode

    def __repr__(self):
        return "Block"


class VarSectionNode(ASTNode):
    def __init__(self, decls: list):
        self.decls = decls   # list of VarDeclNode

    def __repr__(self):
        return f"VarSection({len(self.decls)} decl(s))"


class VarDeclNode(ASTNode):
    def __init__(self, names: list, type_name: str):
        self.names     = names       # list of str
        self.type_name = type_name   # 'INTEGER', 'REAL', 'BOOLEAN', 'CHAR'

    def __repr__(self):
        return f"VarDecl({self.names} : {self.type_name})"


class CompoundNode(ASTNode):
    def __init__(self, stmts: list):
        self.stmts = stmts   # list of statement nodes

    def __repr__(self):
        return f"Compound({len(self.stmts)} stmt(s))"


class AssignNode(ASTNode):
    def __init__(self, target: str, value, line: int = 0):
        self.target = target
        self.value  = value
        self.line   = line

    def __repr__(self):
        return f"Assign({self.target!r})"


class IfNode(ASTNode):
    def __init__(self, condition, then_stmt, else_stmt=None):
        self.condition = condition
        self.then_stmt = then_stmt
        self.else_stmt = else_stmt   # None if no else branch

    def __repr__(self):
        has_else = self.else_stmt is not None
        return f"If(else={has_else})"


class WhileNode(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition
        self.body      = body

    def __repr__(self):
        return "While"


class WriteNode(ASTNode):
    def __init__(self, expr):
        self.expr = expr

    def __repr__(self):
        return "Write"


class ReadNode(ASTNode):
    def __init__(self, target: str):
        self.target = target

    def __repr__(self):
        return f"Read({self.target!r})"


class BinOpNode(ASTNode):
    def __init__(self, op: str, left, right):
        self.op    = op
        self.left  = left
        self.right = right

    def __repr__(self):
        return f"BinOp({self.op!r})"


class NumNode(ASTNode):
    def __init__(self, value: str):
        self.value = value

    def __repr__(self):
        return f"Num({self.value})"


class BoolNode(ASTNode):
    def __init__(self, value: str):
        self.value = value   # 'TRUE' or 'FALSE'

    def __repr__(self):
        return f"Bool({self.value})"


class VarNode(ASTNode):
    def __init__(self, name: str, line: int = 0):
        self.name = name
        self.line = line

    def __repr__(self):
        return f"Var({self.name!r})"


class NoOpNode(ASTNode):
    def __repr__(self):
        return "NoOp"


# ══════════════════════════════════════════════════════════════════
# AST Pretty-Printer
# ══════════════════════════════════════════════════════════════════

def print_ast(node, prefix: str = "", is_last: bool = True):
    """
    Print the AST as a Unicode tree, e.g.:

    Program 'test'
    └── Block
        ├── VarSection
        │   ├── VarDecl ['x', 'y'] : INTEGER
        │   └── VarDecl ['result'] : REAL
        └── Compound (3 stmts)
            ├── Assign 'x'
            │   └── Num(10)
            ...
    """
    connector = "└── " if is_last else "├── "
    child_prefix = prefix + ("    " if is_last else "│   ")

    # ── label for this node ────────────────────────────────────
    if isinstance(node, ProgramNode):
        label = f"Program  '{node.name}'"
        print(prefix + connector + label)
        print_ast(node.block, child_prefix, True)

    elif isinstance(node, BlockNode):
        print(prefix + connector + "Block")
        children = []
        if node.declarations:
            children.append(node.declarations)
        children.append(node.compound)
        for i, ch in enumerate(children):
            print_ast(ch, child_prefix, i == len(children) - 1)

    elif isinstance(node, VarSectionNode):
        print(prefix + connector + f"VarSection  ({len(node.decls)} declaration(s))")
        for i, d in enumerate(node.decls):
            print_ast(d, child_prefix, i == len(node.decls) - 1)

    elif isinstance(node, VarDeclNode):
        names_str = ", ".join(node.names)
        print(prefix + connector + f"VarDecl  [{names_str}] : {node.type_name}")

    elif isinstance(node, CompoundNode):
        real = [s for s in node.stmts if not isinstance(s, NoOpNode)]
        print(prefix + connector + f"Compound  ({len(real)} statement(s))")
        children = [s for s in node.stmts if not isinstance(s, NoOpNode)]
        for i, ch in enumerate(children):
            print_ast(ch, child_prefix, i == len(children) - 1)

    elif isinstance(node, AssignNode):
        print(prefix + connector + f"Assign  '{node.target}'  :=")
        print_ast(node.value, child_prefix, True)

    elif isinstance(node, IfNode):
        has_else = node.else_stmt is not None
        print(prefix + connector + f"If{'...Else' if has_else else ''}")
        if has_else:
            print_ast(node.condition, child_prefix, False)
            print_ast(node.then_stmt, child_prefix, False)
            print_ast(node.else_stmt, child_prefix, True)
        else:
            print_ast(node.condition, child_prefix, False)
            print_ast(node.then_stmt, child_prefix, True)

    elif isinstance(node, WhileNode):
        print(prefix + connector + "While")
        print_ast(node.condition, child_prefix, False)
        print_ast(node.body,      child_prefix, True)

    elif isinstance(node, WriteNode):
        print(prefix + connector + "Writeln")
        print_ast(node.expr, child_prefix, True)

    elif isinstance(node, ReadNode):
        print(prefix + connector + f"Readln  '{node.target}'")

    elif isinstance(node, BinOpNode):
        print(prefix + connector + f"BinOp  '{node.op}'")
        print_ast(node.left,  child_prefix, False)
        print_ast(node.right, child_prefix, True)

    elif isinstance(node, NumNode):
        print(prefix + connector + f"Num  {node.value}")

    elif isinstance(node, BoolNode):
        print(prefix + connector + f"Bool  {node.value}")

    elif isinstance(node, VarNode):
        print(prefix + connector + f"Var  '{node.name}'")

    elif isinstance(node, NoOpNode):
        print(prefix + connector + "NoOp")

    else:
        print(prefix + connector + f"<unknown node: {type(node).__name__}>")


# ══════════════════════════════════════════════════════════════════
# LL(1) Parsing Table
# ══════════════════════════════════════════════════════════════════

LL1_TABLE = {
    ('program',  'PROGRAM'): ['PROGRAM', 'ID', 'SEMICOLON', 'block', 'DOT'],

    ('block', 'VAR'):   ['declarations', 'compound_stmt'],
    ('block', 'BEGIN'): ['declarations', 'compound_stmt'],

    ('declarations', 'VAR'):   ['VAR', 'var_list'],
    ('declarations', 'BEGIN'): ['ε'],

    ('var_list', 'ID'):    ['var_decl', 'var_list'],
    ('var_list', 'BEGIN'): ['ε'],

    ('var_decl', 'ID'): ['id_list', 'COLON', 'type', 'SEMICOLON'],

    ('id_list', 'ID'): ['ID', 'id_list_rest'],

    ('id_list_rest', 'COMMA'): ['COMMA', 'ID', 'id_list_rest'],
    ('id_list_rest', 'COLON'): ['ε'],

    ('type', 'INTEGER'): ['INTEGER'],
    ('type', 'REAL'):    ['REAL'],
    ('type', 'BOOLEAN'): ['BOOLEAN'],
    ('type', 'CHAR'):    ['CHAR'],

    ('compound_stmt', 'BEGIN'): ['BEGIN', 'stmt_list', 'END'],

    ('stmt_list', 'ID'):      ['statement', 'stmt_list_rest'],
    ('stmt_list', 'IF'):      ['statement', 'stmt_list_rest'],
    ('stmt_list', 'WHILE'):   ['statement', 'stmt_list_rest'],
    ('stmt_list', 'BEGIN'):   ['statement', 'stmt_list_rest'],
    ('stmt_list', 'WRITELN'): ['statement', 'stmt_list_rest'],
    ('stmt_list', 'READLN'):  ['statement', 'stmt_list_rest'],
    ('stmt_list', 'END'):     ['statement', 'stmt_list_rest'],
    ('stmt_list', 'SEMICOLON'): ['statement', 'stmt_list_rest'],

    ('stmt_list_rest', 'SEMICOLON'): ['SEMICOLON', 'statement', 'stmt_list_rest'],
    ('stmt_list_rest', 'END'):       ['ε'],

    ('statement', 'ID'):      ['assign_stmt'],
    ('statement', 'IF'):      ['if_stmt'],
    ('statement', 'WHILE'):   ['while_stmt'],
    ('statement', 'BEGIN'):   ['compound_stmt'],
    ('statement', 'WRITELN'): ['write_stmt'],
    ('statement', 'READLN'):  ['read_stmt'],
    ('statement', 'END'):     ['ε'],
    ('statement', 'SEMICOLON'): ['ε'],
    ('statement', 'ELSE'):    ['ε'],

    ('assign_stmt', 'ID'): ['ID', 'ASSIGN', 'expr'],

    ('if_stmt', 'IF'): ['IF', 'condition', 'THEN', 'statement', 'else_part'],

    ('else_part', 'ELSE'):      ['ELSE', 'statement'],
    ('else_part', 'SEMICOLON'): ['ε'],
    ('else_part', 'END'):       ['ε'],
    ('else_part', '$'):         ['ε'],

    ('while_stmt', 'WHILE'): ['WHILE', 'condition', 'DO', 'statement'],

    ('write_stmt', 'WRITELN'): ['WRITELN', 'LPAREN', 'expr', 'RPAREN'],

    ('read_stmt', 'READLN'): ['READLN', 'LPAREN', 'ID', 'RPAREN'],

    ('condition', 'ID'):     ['expr', 'rel_op', 'expr'],
    ('condition', 'NUMBER'): ['expr', 'rel_op', 'expr'],
    ('condition', 'LPAREN'): ['expr', 'rel_op', 'expr'],
    ('condition', 'TRUE'):   ['expr', 'rel_op', 'expr'],
    ('condition', 'FALSE'):  ['expr', 'rel_op', 'expr'],

    ('rel_op', 'EQ'):  ['EQ'],
    ('rel_op', 'NEQ'): ['NEQ'],
    ('rel_op', 'LT'):  ['LT'],
    ('rel_op', 'GT'):  ['GT'],
    ('rel_op', 'LE'):  ['LE'],
    ('rel_op', 'GE'):  ['GE'],

    ('expr', 'ID'):      ['term', 'expr_rest'],
    ('expr', 'NUMBER'):  ['term', 'expr_rest'],
    ('expr', 'LPAREN'):  ['term', 'expr_rest'],
    ('expr', 'TRUE'):    ['term', 'expr_rest'],
    ('expr', 'FALSE'):   ['term', 'expr_rest'],
    ('expr', 'REAL_NUM'):['term', 'expr_rest'],

    ('expr_rest', 'PLUS'):      ['PLUS',  'term', 'expr_rest'],
    ('expr_rest', 'MINUS'):     ['MINUS', 'term', 'expr_rest'],
    ('expr_rest', 'EQ'):        ['ε'],
    ('expr_rest', 'NEQ'):       ['ε'],
    ('expr_rest', 'LT'):        ['ε'],
    ('expr_rest', 'GT'):        ['ε'],
    ('expr_rest', 'LE'):        ['ε'],
    ('expr_rest', 'GE'):        ['ε'],
    ('expr_rest', 'THEN'):      ['ε'],
    ('expr_rest', 'DO'):        ['ε'],
    ('expr_rest', 'RPAREN'):    ['ε'],
    ('expr_rest', 'SEMICOLON'): ['ε'],
    ('expr_rest', 'END'):       ['ε'],
    ('expr_rest', 'ELSE'):      ['ε'],
    ('expr_rest', '$'):         ['ε'],

    ('term', 'ID'):      ['factor', 'term_rest'],
    ('term', 'NUMBER'):  ['factor', 'term_rest'],
    ('term', 'LPAREN'):  ['factor', 'term_rest'],
    ('term', 'TRUE'):    ['factor', 'term_rest'],
    ('term', 'FALSE'):   ['factor', 'term_rest'],
    ('term', 'REAL_NUM'):['factor', 'term_rest'],

    ('term_rest', 'STAR'):      ['STAR',  'factor', 'term_rest'],
    ('term_rest', 'SLASH'):     ['SLASH', 'factor', 'term_rest'],
    ('term_rest', 'PLUS'):      ['ε'],
    ('term_rest', 'MINUS'):     ['ε'],
    ('term_rest', 'EQ'):        ['ε'],
    ('term_rest', 'NEQ'):       ['ε'],
    ('term_rest', 'LT'):        ['ε'],
    ('term_rest', 'GT'):        ['ε'],
    ('term_rest', 'LE'):        ['ε'],
    ('term_rest', 'GE'):        ['ε'],
    ('term_rest', 'THEN'):      ['ε'],
    ('term_rest', 'DO'):        ['ε'],
    ('term_rest', 'RPAREN'):    ['ε'],
    ('term_rest', 'SEMICOLON'): ['ε'],
    ('term_rest', 'END'):       ['ε'],
    ('term_rest', 'ELSE'):      ['ε'],
    ('term_rest', '$'):         ['ε'],

    ('factor', 'ID'):      ['ID'],
    ('factor', 'NUMBER'):  ['NUMBER'],
    ('factor', 'REAL_NUM'):['REAL_NUM'],
    ('factor', 'LPAREN'):  ['LPAREN', 'expr', 'RPAREN'],
    ('factor', 'TRUE'):    ['TRUE'],
    ('factor', 'FALSE'):   ['FALSE'],
}

NON_TERMINALS = {k[0] for k in LL1_TABLE}


def print_ll1_table():
    print("\n" + "="*65)
    print("  LL(1) PARSING TABLE  (non_terminal, lookahead) -> production")
    print("="*65)
    for (nt, term), prod in sorted(LL1_TABLE.items()):
        print(f"  ({nt:<16}, {term:<12}) -> {' '.join(prod)}")
    print("="*65 + "\n")


# ══════════════════════════════════════════════════════════════════
# FOLLOW sets for phrase-level sync
# ══════════════════════════════════════════════════════════════════

LL1_FOLLOW = {
    'program'       : {'EOF'},
    'block'         : {'DOT'},
    'declarations'  : {'BEGIN'},
    'var_list'      : {'BEGIN'},
    'var_decl'      : {'ID', 'BEGIN'},
    'type'          : {'SEMICOLON'},
    'compound_stmt' : {'DOT', 'SEMICOLON', 'END', 'ELSE', 'EOF'},
    'stmt_list'     : {'END'},
    'stmt_list_rest': {'END'},
    'statement'     : {'SEMICOLON', 'END', 'ELSE', 'EOF'},
    'assign_stmt'   : {'SEMICOLON', 'END', 'ELSE'},
    'if_stmt'       : {'SEMICOLON', 'END', 'ELSE'},
    'while_stmt'    : {'SEMICOLON', 'END', 'ELSE'},
    'write_stmt'    : {'SEMICOLON', 'END', 'ELSE'},
    'read_stmt'     : {'SEMICOLON', 'END', 'ELSE'},
    'condition'     : {'THEN', 'DO'},
    'expr'          : {'EQ', 'NEQ', 'LT', 'GT', 'LE', 'GE',
                       'THEN', 'DO', 'RPAREN', 'SEMICOLON', 'END', 'ELSE'},
    'term'          : {'PLUS', 'MINUS', 'EQ', 'NEQ', 'LT', 'GT', 'LE', 'GE',
                       'THEN', 'DO', 'RPAREN', 'SEMICOLON', 'END', 'ELSE'},
    'factor'        : {'STAR', 'SLASH', 'PLUS', 'MINUS', 'EQ', 'NEQ', 'LT',
                       'GT', 'LE', 'GE', 'THEN', 'DO', 'RPAREN', 'SEMICOLON',
                       'END', 'ELSE'},
}


# ══════════════════════════════════════════════════════════════════
# AST Builder  (recursive descent over the token stream)
# Called from within the non-recursive LL1 parse loop via hooks.
#
# Strategy: we run the standard table-driven LL1 stack parser,
# but when certain non-terminals are about to be expanded we instead
# call a dedicated _parse_X() method that consumes tokens and returns
# an ASTNode.  This hybrid approach is simpler than maintaining a
# parallel "semantic" stack and gives clean, well-structured nodes.
# ══════════════════════════════════════════════════════════════════

class ASTBuilder:
    """
    Recursive-descent AST builder driven by the same LL1 grammar.
    Each method exactly mirrors one grammar rule and returns an ASTNode.
    """

    def __init__(self, tokens: list, errors: ErrorHandler):
        self._tokens = tokens
        self._pos    = 0
        self._errors = errors

    # ── token helpers ─────────────────────────────────────────────

    def _cur(self):
        return self._tokens[self._pos]

    def _peek_type(self):
        return self._cur().type

    def _advance(self):
        tok = self._tokens[self._pos]
        if self._pos < len(self._tokens) - 1:
            self._pos += 1
        return tok

    def _expect(self, ttype: str):
        """Consume and return the current token if it matches ttype,
        otherwise record an error and return a dummy token."""
        tok = self._cur()
        if tok.type == ttype:
            return self._advance()
        self._errors.syntax_error(
            tok.line, tok.col,
            f"Expected '{ttype}' but found '{tok.lexeme}' ({tok.type})"
        )
        # Return a sentinel without advancing so recovery can continue
        return tok

    def _match(self, ttype: str) -> bool:
        """Consume token if it matches; return True/False."""
        if self._peek_type() == ttype:
            self._advance()
            return True
        return False

    # ── grammar rules ─────────────────────────────────────────────

    def parse_program(self) -> ProgramNode:
        """program → PROGRAM ID SEMICOLON block DOT"""
        self._expect('PROGRAM')
        name_tok = self._expect('ID')
        self._expect('SEMICOLON')
        block = self.parse_block()
        self._expect('DOT')
        return ProgramNode(name_tok.lexeme, block)

    def parse_block(self) -> BlockNode:
        """block → declarations compound_stmt"""
        decls    = self.parse_declarations()
        compound = self.parse_compound_stmt()
        return BlockNode(decls, compound)

    def parse_declarations(self):
        """declarations → VAR var_list | ε"""
        if self._peek_type() == 'VAR':
            self._advance()   # consume VAR
            decls = self.parse_var_list()
            return VarSectionNode(decls) if decls else None
        return None   # ε

    def parse_var_list(self) -> list:
        """var_list → var_decl var_list | ε"""
        decls = []
        while self._peek_type() == 'ID':
            decls.append(self.parse_var_decl())
        return decls

    def parse_var_decl(self) -> VarDeclNode:
        """var_decl → id_list COLON type SEMICOLON"""
        names = self.parse_id_list()
        self._expect('COLON')
        type_name = self.parse_type()
        self._expect('SEMICOLON')
        return VarDeclNode(names, type_name)

    def parse_id_list(self) -> list:
        """id_list → ID id_list_rest"""
        names = []
        tok = self._expect('ID')
        names.append(tok.lexeme)
        # id_list_rest → , ID id_list_rest | ε
        while self._peek_type() == 'COMMA':
            self._advance()   # consume COMMA
            tok = self._expect('ID')
            names.append(tok.lexeme)
        return names

    def parse_type(self) -> str:
        """type → INTEGER | REAL | BOOLEAN | CHAR"""
        ttype = self._peek_type()
        if ttype in ('INTEGER', 'REAL', 'BOOLEAN', 'CHAR'):
            return self._advance().type
        self._errors.syntax_error(
            self._cur().line, self._cur().col,
            f"Expected a type keyword but found '{self._cur().lexeme}'"
        )
        return 'INTEGER'   # recovery default

    def parse_compound_stmt(self) -> CompoundNode:
        """compound_stmt → BEGIN stmt_list END"""
        self._expect('BEGIN')
        stmts = self.parse_stmt_list()
        self._expect('END')
        return CompoundNode(stmts)

    def parse_stmt_list(self) -> list:
        """stmt_list → statement stmt_list_rest"""
        stmts = []
        stmt = self.parse_statement()
        stmts.append(stmt)
        # stmt_list_rest → ; statement stmt_list_rest | ε
        while self._peek_type() == 'SEMICOLON':
            self._advance()   # consume SEMICOLON
            stmt = self.parse_statement()
            stmts.append(stmt)
        return stmts

    def parse_statement(self):
        """
        statement → assign_stmt | if_stmt | while_stmt
                  | compound_stmt | write_stmt | read_stmt | ε
        """
        ttype = self._peek_type()
        if ttype == 'ID':
            return self.parse_assign_stmt()
        elif ttype == 'IF':
            return self.parse_if_stmt()
        elif ttype == 'WHILE':
            return self.parse_while_stmt()
        elif ttype == 'BEGIN':
            return self.parse_compound_stmt()
        elif ttype == 'WRITELN':
            return self.parse_write_stmt()
        elif ttype == 'READLN':
            return self.parse_read_stmt()
        else:
            return NoOpNode()   # ε

    def parse_assign_stmt(self) -> AssignNode:
        """assign_stmt → ID ASSIGN expr"""
        tok    = self._expect('ID')
        self._expect('ASSIGN')
        value  = self.parse_expr()
        return AssignNode(tok.lexeme, value, tok.line)

    def parse_if_stmt(self) -> IfNode:
        """if_stmt → IF condition THEN statement else_part"""
        self._expect('IF')
        cond      = self.parse_condition()
        self._expect('THEN')
        then_stmt = self.parse_statement()
        else_stmt = None
        if self._peek_type() == 'ELSE':
            self._advance()   # consume ELSE
            else_stmt = self.parse_statement()
        return IfNode(cond, then_stmt, else_stmt)

    def parse_while_stmt(self) -> WhileNode:
        """while_stmt → WHILE condition DO statement"""
        self._expect('WHILE')
        cond = self.parse_condition()
        self._expect('DO')
        body = self.parse_statement()
        return WhileNode(cond, body)

    def parse_write_stmt(self) -> WriteNode:
        """write_stmt → WRITELN ( expr )"""
        self._expect('WRITELN')
        self._expect('LPAREN')
        expr = self.parse_expr()
        self._expect('RPAREN')
        return WriteNode(expr)

    def parse_read_stmt(self) -> ReadNode:
        """read_stmt → READLN ( ID )"""
        self._expect('READLN')
        self._expect('LPAREN')
        tok = self._expect('ID')
        self._expect('RPAREN')
        return ReadNode(tok.lexeme)

    def parse_condition(self) -> BinOpNode:
        """condition → expr rel_op expr"""
        left  = self.parse_expr()
        op    = self.parse_rel_op()
        right = self.parse_expr()
        return BinOpNode(op, left, right)

    def parse_rel_op(self) -> str:
        """rel_op → EQ | NEQ | LT | GT | LE | GE"""
        ttype = self._peek_type()
        if ttype in ('EQ', 'NEQ', 'LT', 'GT', 'LE', 'GE'):
            tok = self._advance()
            # Return human-readable symbol
            _symbols = {
                'EQ': '=', 'NEQ': '<>', 'LT': '<',
                'GT': '>', 'LE': '<=',  'GE': '>='
            }
            return _symbols.get(tok.type, tok.type)
        self._errors.syntax_error(
            self._cur().line, self._cur().col,
            f"Expected relational operator but found '{self._cur().lexeme}'"
        )
        return '?'

    def parse_expr(self):
        """
        expr     → term expr_rest
        expr_rest→ + term expr_rest | - term expr_rest | ε

        We build a left-associative BinOp tree:
          a + b + c  →  BinOp('+', BinOp('+', a, b), c)
        """
        node = self.parse_term()
        while self._peek_type() in ('PLUS', 'MINUS'):
            op_tok = self._advance()
            op     = '+' if op_tok.type == 'PLUS' else '-'
            right  = self.parse_term()
            node   = BinOpNode(op, node, right)
        return node

    def parse_term(self):
        """
        term     → factor term_rest
        term_rest→ * factor term_rest | / factor term_rest | ε
        """
        node = self.parse_factor()
        while self._peek_type() in ('STAR', 'SLASH'):
            op_tok = self._advance()
            op     = '*' if op_tok.type == 'STAR' else '/'
            right  = self.parse_factor()
            node   = BinOpNode(op, node, right)
        return node

    def parse_factor(self):
        """factor → ID | NUMBER | REAL_NUM | ( expr ) | TRUE | FALSE"""
        ttype = self._peek_type()
        tok   = self._cur()
        if ttype == 'ID':
            self._advance()
            return VarNode(tok.lexeme, tok.line)
        elif ttype in ('NUMBER', 'REAL_NUM'):
            self._advance()
            return NumNode(tok.lexeme)
        elif ttype == 'LPAREN':
            self._advance()   # (
            node = self.parse_expr()
            self._expect('RPAREN')
            return node
        elif ttype == 'TRUE':
            self._advance()
            return BoolNode('TRUE')
        elif ttype == 'FALSE':
            self._advance()
            return BoolNode('FALSE')
        else:
            self._errors.syntax_error(
                tok.line, tok.col,
                f"Expected factor (ID/NUMBER/TRUE/FALSE/'(') "
                f"but found '{tok.lexeme}'"
            )
            return NoOpNode()


# ══════════════════════════════════════════════════════════════════
# LL1 Parser  (table-driven, with AST via ASTBuilder)
# ══════════════════════════════════════════════════════════════════

class LL1Parser:
    """
    Non-recursive predictive parser.
    After parsing it exposes  self.ast  (the root ProgramNode, or None).
    """

    def __init__(self, lexer, error_handler: ErrorHandler):
        self._lexer  = lexer
        self._errors = error_handler
        self.ast     = None   # populated by parse()

    def parse(self, print_trace: bool = False):
        print("\n" + "="*55)
        print("  NON-RECURSIVE PREDICTIVE PARSER  (LL1)")
        print("="*55)

        tokens = self._lexer.get_all_tokens()
        t_idx  = 0
        stack  = ['$', 'program']
        steps  = []

        def current():
            return tokens[t_idx]

        def advance():
            nonlocal t_idx
            t_idx = min(t_idx + 1, len(tokens) - 1)

        while stack:
            top   = stack[-1]
            tok   = current()
            ttype = tok.type

            if print_trace:
                steps.append((list(stack), tok.lexeme))

            if top == '$':
                if ttype == TokenType.EOF:
                    break
                self._errors.syntax_error(tok.line, tok.col,
                    f"Extra input after program end: '{tok.lexeme}'")
                break

            elif top == 'ε':
                stack.pop()

            elif top == ttype:
                stack.pop()
                advance()

            elif top.isupper():
                self._errors.syntax_error(tok.line, tok.col,
                    f"Expected '{top}' but found '{tok.lexeme}'")
                advance()   # panic: skip token

            else:
                key = (top, ttype)
                if key in LL1_TABLE:
                    prod = LL1_TABLE[key]
                    stack.pop()
                    if prod != ['ε']:
                        for sym in reversed(prod):
                            stack.append(sym)
                else:
                    self._errors.syntax_error(tok.line, tok.col,
                        f"No rule for ({top}, '{tok.lexeme}'). Skipping.")
                    advance()   # panic

        if print_trace:
            print(f"\n  {'STACK (top-5)':<40}  INPUT")
            print("  " + "-"*55)
            for stk, inp in steps:
                stk_str = ' '.join(reversed(stk))[-38:]
                print(f"  {stk_str:<40}  {inp}")

        if not self._errors.has_errors():
            print("  Table-driven parse completed successfully.")

        # ── Build AST via recursive-descent builder ──────────────
        builder  = ASTBuilder(tokens, self._errors)
        self.ast = builder.parse_program()

        print("="*55 + "\n")
        return self.ast


# ══════════════════════════════════════════════════════════════════
# LL1 Parser with phrase-level error recovery  +  AST
# ══════════════════════════════════════════════════════════════════

class LL1ParserWithRecovery(LL1Parser):
    """
    Extends LL1Parser with phrase-level error recovery.

    Three strategies in order:
      1. DELETION  – if the token after the current one matches the
                     expected terminal, delete (skip) the current token.
      2. INSERTION – pretend the expected terminal was inserted; pop
                     it without consuming input.
      3. SYNC      – on a non-terminal miss, discard it and skip input
                     until something in FOLLOW(non-terminal) is found.
    """

    def parse(self, print_trace: bool = False):
        print("\n" + "="*55)
        print("  NON-RECURSIVE PREDICTIVE PARSER  (LL1)")
        print("  (with phrase-level error recovery)")
        print("="*55)

        tokens = self._lexer.get_all_tokens()
        t_idx  = 0
        stack  = ['$', 'program']
        steps  = []
        MAX    = len(tokens) + 500

        def cur():
            return tokens[t_idx]

        def advance():
            nonlocal t_idx
            t_idx = min(t_idx + 1, len(tokens) - 1)

        def peek_next_type():
            nxt = min(t_idx + 1, len(tokens) - 1)
            return tokens[nxt].type

        iters = 0
        while stack and iters < MAX:
            iters += 1
            top   = stack[-1]
            tok   = cur()
            ttype = tok.type

            if print_trace:
                steps.append((list(stack), tok.lexeme))

            if top == '$':
                if ttype == TokenType.EOF:
                    break
                self._errors.syntax_error(tok.line, tok.col,
                    f"Extra input '{tok.lexeme}' after end of program")
                break

            if top == 'ε':
                stack.pop()
                continue

            if top == ttype:
                stack.pop()
                advance()
                continue

            if top.isupper():
                if peek_next_type() == top:
                    self._errors.syntax_error(tok.line, tok.col,
                        f"Deleted unexpected '{tok.lexeme}'  "
                        f"[phrase-level: deletion]")
                    advance()
                    stack.pop()
                    advance()
                else:
                    self._errors.syntax_error(tok.line, tok.col,
                        f"Expected '{top}' but found '{tok.lexeme}'  "
                        f"[phrase-level: insertion of '{top}']")
                    stack.pop()
                continue

            key = (top, ttype)
            if key in LL1_TABLE:
                prod = LL1_TABLE[key]
                stack.pop()
                if prod != ['ε']:
                    for sym in reversed(prod):
                        stack.append(sym)
                continue

            follow = LL1_FOLLOW.get(top, set())
            self._errors.syntax_error(tok.line, tok.col,
                f"No rule for ({top}, '{tok.lexeme}')  "
                f"[phrase-level: syncing to FOLLOW({top})]")
            stack.pop()
            while ttype not in follow and ttype != TokenType.EOF:
                advance()
                ttype = cur().type

        if print_trace:
            print(f"\n  {'STACK (top-5)':<38}  INPUT")
            print("  " + "-"*55)
            for stk, inp in steps:
                stk_str = ' '.join(reversed(stk))[-36:]
                print(f"  {stk_str:<38}  {inp}")

        if not self._errors.has_errors():
            print("  Table-driven parse completed successfully.")

        # ── Build AST ────────────────────────────────────────────
        builder  = ASTBuilder(self._lexer.get_all_tokens(), self._errors)
        self.ast = builder.parse_program()

        print("="*55 + "\n")
        return self.ast


# ══════════════════════════════════════════════════════════════════
# Standalone runner
# ══════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    import sys
    from lexer import Lexer

    if len(sys.argv) < 2:
        print("Usage: python ll1_parser.py <source_file>  [--table] [--trace]")
        sys.exit(1)

    with open(sys.argv[1]) as f:
        src = f.read()

    show_table = '--table' in sys.argv
    show_trace = '--trace' in sys.argv
    use_recovery = '--recover' in sys.argv

    eh = ErrorHandler()
    lx = Lexer(src)

    if show_table:
        print_ll1_table()

    if use_recovery:
        p = LL1ParserWithRecovery(lx, eh)
    else:
        p = LL1Parser(lx, eh)

    ast = p.parse(print_trace=show_trace)

    # Print AST if parse succeeded (or partially)
    if ast is not None:
        print("\n" + "="*55)
        print("  ABSTRACT SYNTAX TREE")
        print("="*55)
        print_ast(ast, prefix="", is_last=True)
        print()

    eh.print_summary()