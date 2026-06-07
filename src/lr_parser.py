"""
lr_parser.py  -  LR Parser - SLR(1)
=====================================
Fully corrected SLR(1) parser for the Pascal subset.

Augmented productions:
  0:  S'           → program
  1:  program      → PROGRAM ID SEMICOLON block DOT
  2:  block        → declarations compound_stmt
  3:  declarations → VAR var_list
  4:  declarations → ε
  5:  var_list     → var_decl var_list
  6:  var_list     → ε
  7:  var_decl     → id_list COLON type SEMICOLON
  8:  id_list      → ID
  9:  id_list      → ID COMMA id_list
  10: type         → INTEGER
  11: type         → REAL
  12: type         → BOOLEAN
  13: type         → CHAR
  14: compound_stmt→ BEGIN stmt_list END
  15: stmt_list    → statement SEMICOLON stmt_list
  16: stmt_list    → statement
  17: statement    → assign_stmt
  18: statement    → if_stmt
  19: statement    → while_stmt
  20: statement    → compound_stmt
  21: statement    → write_stmt
  22: statement    → read_stmt
  23: statement    → ε
  24: assign_stmt  → ID ASSIGN expr
  25: if_stmt      → IF condition THEN statement
  26: if_stmt      → IF condition THEN statement ELSE statement
  27: while_stmt   → WHILE condition DO statement
  28: write_stmt   → WRITELN LPAREN expr RPAREN
  29: read_stmt    → READLN LPAREN ID RPAREN
  30: condition    → expr rel_op expr
  31: expr         → expr PLUS term
  32: expr         → expr MINUS term
  33: expr         → term
  34: term         → term STAR factor
  35: term         → term SLASH factor
  36: term         → factor
  37: factor       → ID
  38: factor       → NUMBER
  39: factor       → LPAREN expr RPAREN
  40: factor       → TRUE
  41: factor       → FALSE
  42: rel_op       → EQ
  43: rel_op       → NEQ
  44: rel_op       → LT
  45: rel_op       → GT
  46: rel_op       → LE
  47: rel_op       → GE

State layout (hand-derived from LR(0) items + SLR follow sets):

  s0 : S' → . program
  s1 : program → PROGRAM . ID SEMICOLON block DOT
  s2 : program → PROGRAM ID . SEMICOLON block DOT
  s3 : program → PROGRAM ID SEMICOLON . block DOT
       block → . declarations compound_stmt
       declarations → . VAR var_list
       declarations → .                              [FOLLOW(declarations)={BEGIN}]
  s4 : block → declarations . compound_stmt
       compound_stmt → . BEGIN stmt_list END
  s5 : program → PROGRAM ID SEMICOLON block . DOT
  s6 : declarations → VAR . var_list
       var_list → . var_decl var_list
       var_list → .                                  [FOLLOW(var_list)={BEGIN}]
       var_decl → . id_list COLON type SEMICOLON
       id_list → . ID
       id_list → . ID COMMA id_list
  s7 : compound_stmt → BEGIN . stmt_list END
       (stmt_list items — see below)
  s8 : declarations → VAR var_list .                 r3
  s9 : var_list → var_decl . var_list
       (same var_list items as s6)
  s10: var_decl → id_list . COLON type SEMICOLON
  s11: id_list → ID .                                r8  on COLON
       id_list → ID . COMMA id_list                  shift COMMA→s12
  s12: id_list → ID COMMA . id_list
       id_list → . ID
       id_list → . ID COMMA id_list
  s13: id_list → ID COMMA id_list .                  r9
  s14: var_decl → id_list COLON . type SEMICOLON
       type → . INTEGER / REAL / BOOLEAN / CHAR
  s15: type → INTEGER .                              r10
  s16: type → REAL .                                 r11
  s17: type → BOOLEAN .                              r12
  s18: type → CHAR .                                 r13
  s19: var_decl → id_list COLON type . SEMICOLON
  s20: var_decl → id_list COLON type SEMICOLON .    r7
  s21: var_list → var_decl var_list .                r5
  s22: compound_stmt → BEGIN stmt_list . END
  s23: stmt_list → statement . SEMICOLON stmt_list   shift SEMI→s24
       stmt_list → statement .                       r16  on END
  s24: stmt_list → statement SEMICOLON . stmt_list
       (stmt_list items)
  s25: stmt_list → statement SEMICOLON stmt_list .   r15
  s26: compound_stmt → BEGIN stmt_list END .         r14
  --- statement items ---
  s27: assign_stmt: ID seen (but may also be factor→ID)
       We handle this by: on seeing ID in stmt context → shift to s27
       s27: assign_stmt → ID . ASSIGN expr            shift ASSIGN→s28
            factor → ID .                             r37  (on expr follow)
  s28: assign_stmt → ID ASSIGN . expr
       (expr items)
  s29: if_stmt → IF . condition THEN ...
       (condition = expr rel_op expr, so parse expr first)
  s30: while_stmt → WHILE . condition DO ...
  s31: write_stmt → WRITELN . LPAREN expr RPAREN
  s32: read_stmt  → READLN  . LPAREN ID   RPAREN
  --- expr/term/factor states ---
  s33: expr → term .                                  r33  (+follow)
       term → term . STAR factor
       term → term . SLASH factor
  s34: term → factor .                               r36
  s35: factor → ID .                                 r37
  s36: factor → NUMBER .                             r38
  s37: factor → LPAREN . expr RPAREN
  s38: factor → TRUE .                               r40
  s39: factor → FALSE .                              r41
  s40: expr → expr . PLUS term
       expr → expr . MINUS term
       (expr is complete here for assign rhs)
  s41: assign_stmt → ID ASSIGN expr .               r24
  s42: term → term STAR . factor
  s43: term → term SLASH . factor
  s44: term → term STAR factor .                    r34
  s45: term → term SLASH factor .                   r35
  s46: expr → expr PLUS . term
  s47: expr → expr MINUS . term
  s48: expr → expr PLUS term .                      r31
  s49: expr → expr MINUS term .                     r32
  s50: factor → LPAREN expr . RPAREN
       (expr items: +/-)
  s51: factor → LPAREN expr RPAREN .                r39
  --- condition states ---
  s52: condition: after IF, parse expr → s52 holds expr for condition
       expr → expr . PLUS term  (shift)
       expr → expr . MINUS term (shift)
       condition → expr . rel_op expr
  s53: condition → expr rel_op . expr  (second expr)
  s54: condition → expr rel_op expr .  r30
       (expr follow: THEN/DO)
  s55: expr for WHILE condition
  s56: rel_op states: EQ→s57, NEQ→s58, LT→s59, GT→s60, LE→s61, GE→s62
       (all reduce to rel_op, goto s53/s67)
  --- if/while completion ---
  s63: if_stmt → IF condition . THEN statement [ELSE statement]
  s64: while_stmt → WHILE condition . DO statement
  s65: if_stmt → IF condition THEN . statement
  s66: while_stmt → WHILE condition DO . statement
  s67: if_stmt → IF condition THEN statement .      r25 / shift ELSE
  s68: while_stmt → WHILE condition DO statement .  r27
  s69: if_stmt → IF condition THEN statement ELSE . statement
  s70: if_stmt → IF condition THEN statement ELSE statement .  r26
  --- write/read ---
  s71: write_stmt → WRITELN LPAREN . expr RPAREN
  s72: write_stmt → WRITELN LPAREN expr . RPAREN  (+/- shifts)
  s73: write_stmt → WRITELN LPAREN expr RPAREN .  r28
  s74: read_stmt  → READLN  LPAREN . ID RPAREN
  s75: read_stmt  → READLN  LPAREN ID . RPAREN
  s76: read_stmt  → READLN  LPAREN ID RPAREN .    r29
"""

from grammar import TokenType
from error_handler import ErrorHandler

# ──────────────────────────────────────────────────────────────
# Productions  (lhs, [rhs symbols])
# ──────────────────────────────────────────────────────────────
PRODUCTIONS = {
    0:  ('S_prime',      ['program']),
    1:  ('program',      ['PROGRAM', 'ID', 'SEMICOLON', 'block', 'DOT']),
    2:  ('block',        ['declarations', 'compound_stmt']),
    3:  ('declarations', ['VAR', 'var_list']),
    4:  ('declarations', []),
    5:  ('var_list',     ['var_decl', 'var_list']),
    6:  ('var_list',     []),
    7:  ('var_decl',     ['id_list', 'COLON', 'type', 'SEMICOLON']),
    8:  ('id_list',      ['ID']),
    9:  ('id_list',      ['ID', 'COMMA', 'id_list']),
    10: ('type',         ['INTEGER']),
    11: ('type',         ['REAL']),
    12: ('type',         ['BOOLEAN']),
    13: ('type',         ['CHAR']),
    14: ('compound_stmt',['BEGIN', 'stmt_list', 'END']),
    15: ('stmt_list',    ['statement', 'SEMICOLON', 'stmt_list']),
    16: ('stmt_list',    ['statement']),
    17: ('statement',    ['assign_stmt']),
    18: ('statement',    ['if_stmt']),
    19: ('statement',    ['while_stmt']),
    20: ('statement',    ['compound_stmt']),
    21: ('statement',    ['write_stmt']),
    22: ('statement',    ['read_stmt']),
    23: ('statement',    []),
    24: ('assign_stmt',  ['ID', 'ASSIGN', 'expr']),
    25: ('if_stmt',      ['IF', 'condition', 'THEN', 'statement']),
    26: ('if_stmt',      ['IF', 'condition', 'THEN', 'statement', 'ELSE', 'statement']),
    27: ('while_stmt',   ['WHILE', 'condition', 'DO', 'statement']),
    28: ('write_stmt',   ['WRITELN', 'LPAREN', 'expr', 'RPAREN']),
    29: ('read_stmt',    ['READLN',  'LPAREN', 'ID',   'RPAREN']),
    30: ('condition',    ['expr', 'rel_op', 'expr']),
    31: ('expr',         ['expr', 'PLUS',  'term']),
    32: ('expr',         ['expr', 'MINUS', 'term']),
    33: ('expr',         ['term']),
    34: ('term',         ['term', 'STAR',  'factor']),
    35: ('term',         ['term', 'SLASH', 'factor']),
    36: ('term',         ['factor']),
    37: ('factor',       ['ID']),
    38: ('factor',       ['NUMBER']),
    39: ('factor',       ['LPAREN', 'expr', 'RPAREN']),
    40: ('factor',       ['TRUE']),
    41: ('factor',       ['FALSE']),
    42: ('rel_op',       ['EQ']),
    43: ('rel_op',       ['NEQ']),
    44: ('rel_op',       ['LT']),
    45: ('rel_op',       ['GT']),
    46: ('rel_op',       ['LE']),
    47: ('rel_op',       ['GE']),
}

# ──────────────────────────────────────────────────────────────
# Helper: follow sets needed for reduce decisions
# ──────────────────────────────────────────────────────────────
# These are the terminals on which we reduce each non-terminal
# (taken from grammar.py FOLLOW sets + $ for program)

_STMT_FOLLOW     = {'SEMICOLON', 'END', 'ELSE', '$'}
_EXPR_FOLLOW     = {'EQ', 'NEQ', 'LT', 'GT', 'LE', 'GE',
                    'THEN', 'DO', 'RPAREN',
                    'SEMICOLON', 'END', 'ELSE', '$'}
_TERM_FOLLOW     = _EXPR_FOLLOW | {'PLUS', 'MINUS'}
# factor → factor: reduce on anything that can follow a factor in a term,
# i.e., STAR and SLASH trigger term → term STAR/SLASH factor after the
# term reduces, so factor reduces on STAR/SLASH too.
_FACTOR_FOLLOW   = _TERM_FOLLOW | {'STAR', 'SLASH'}

def _r(n):
    """Shorthand: reduce action."""
    return ('r', n)

def _s(n):
    """Shorthand: shift action."""
    return ('s', n)

# ──────────────────────────────────────────────────────────────
# Terminals that can start an expression / factor
# ──────────────────────────────────────────────────────────────
_EXPR_STARTERS = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# ──────────────────────────────────────────────────────────────
# Terminals that can start a statement
# ──────────────────────────────────────────────────────────────
def _stmt_shifts(id_state, if_state, while_state,
                 begin_state, writeln_state, readln_state,
                 epsilon_followers):
    """Return action-table entries for a state that begins a statement."""
    d = {
        'ID':      _s(id_state),
        'IF':      _s(if_state),
        'WHILE':   _s(while_state),
        'BEGIN':   _s(begin_state),
        'WRITELN': _s(writeln_state),
        'READLN':  _s(readln_state),
    }
    # statement → ε  reduces on FOLLOW(statement)
    for t in epsilon_followers:
        d[t] = _r(23)
    return d

# ──────────────────────────────────────────────────────────────
# ACTION TABLE
# ──────────────────────────────────────────────────────────────
#
# State numbering follows the derivation in the module docstring above,
# but consolidated to remove gaps. States are renumbered sequentially.
#
# Key design decisions:
#   • Expressions inside assign, write, condition, parens all share
#     the same factor/term/expr states (35-51) via the GOTO table.
#   • "ID" in a statement context goes to s27, which handles both
#     assign_stmt (ID ASSIGN ...) and factor→ID (reduced on expr follow).
#   • var_list epsilon (prod 6) reduces on BEGIN only.
#   • declarations epsilon (prod 4) reduces on BEGIN only.
#

ACTION = {}

# ── s0: start ─────────────────────────────────────────────────
ACTION[0] = {'PROGRAM': _s(1)}

# ── s1: program → PROGRAM . ID SEMICOLON block DOT ────────────
ACTION[1] = {'ID': _s(2)}

# ── s2: program → PROGRAM ID . SEMICOLON block DOT ────────────
ACTION[2] = {'SEMICOLON': _s(3)}

# ── s3: program → PROGRAM ID SEMICOLON . block DOT ────────────
#   block → . declarations compound_stmt
#   declarations → . VAR var_list
#   declarations → .  (ε, follow={BEGIN})
ACTION[3] = {
    'VAR':   _s(6),     # declarations → VAR . var_list
    'BEGIN': _r(4),     # declarations → ε
}

# ── s4: block → declarations . compound_stmt ──────────────────
#   compound_stmt → . BEGIN stmt_list END
ACTION[4] = {'BEGIN': _s(7)}

# ── s5: program → PROGRAM ID SEMICOLON block . DOT ────────────
ACTION[5] = {'DOT': _s(100)}  # s100 = accept state

# ── s6: declarations → VAR . var_list ─────────────────────────
#   var_list → . var_decl var_list
#   var_list → .  (ε, follow={BEGIN})
#   var_decl → . id_list COLON type SEMICOLON
#   id_list → . ID  /  . ID COMMA id_list
ACTION[6] = {
    'ID':    _s(11),   # start of id_list
    'BEGIN': _r(6),    # var_list → ε
}

# ── s7: compound_stmt → BEGIN . stmt_list END ─────────────────
ACTION[7] = _stmt_shifts(
    id_state=27, if_state=29, while_state=30,
    begin_state=7, writeln_state=31, readln_state=32,
    epsilon_followers={'SEMICOLON', 'END'}
)

# ── s8: declarations → VAR var_list . ─────────────────────────  r3
ACTION[8] = {'BEGIN': _r(3)}

# ── s9: var_list → var_decl . var_list ────────────────────────
#   (same as s6 but no DOT for program end here)
ACTION[9] = {
    'ID':    _s(11),
    'BEGIN': _r(6),    # var_list → ε
}

# ── s10: var_decl → id_list . COLON type SEMICOLON ────────────
ACTION[10] = {'COLON': _s(14)}

# ── s11: id_list → ID .  (r8 on COLON)
#         id_list → ID . COMMA id_list
ACTION[11] = {
    'COLON': _r(8),    # id_list → ID
    'COMMA': _s(12),   # id_list → ID COMMA id_list
}

# ── s12: id_list → ID COMMA . id_list ─────────────────────────
ACTION[12] = {'ID': _s(11)}

# ── s13: id_list → ID COMMA id_list .  r9 ─────────────────────
ACTION[13] = {'COLON': _r(9)}

# ── s14: var_decl → id_list COLON . type SEMICOLON ────────────
ACTION[14] = {
    'INTEGER': _s(15),
    'REAL':    _s(16),
    'BOOLEAN': _s(17),
    'CHAR':    _s(18),
}

# ── s15-18: type terminals ─────────────────────────────────────
ACTION[15] = {'SEMICOLON': _r(10)}  # type → INTEGER
ACTION[16] = {'SEMICOLON': _r(11)}  # type → REAL
ACTION[17] = {'SEMICOLON': _r(12)}  # type → BOOLEAN
ACTION[18] = {'SEMICOLON': _r(13)}  # type → CHAR

# ── s19: var_decl → id_list COLON type . SEMICOLON ────────────
ACTION[19] = {'SEMICOLON': _s(20)}

# ── s20: var_decl → id_list COLON type SEMICOLON .  r7 ─────────
ACTION[20] = {
    'ID':    _r(7),
    'BEGIN': _r(7),
}

# ── s21: var_list → var_decl var_list .  r5 ───────────────────
ACTION[21] = {'BEGIN': _r(5)}

# ── s22: compound_stmt → BEGIN stmt_list . END ────────────────
ACTION[22] = {'END': _s(26)}

# ── s23: stmt_list → statement . SEMICOLON stmt_list
#         stmt_list → statement .  (r16 on END)
ACTION[23] = {
    'SEMICOLON': _s(24),
    'END':       _r(16),
    'ELSE':      _r(16),   # statement may be empty inside if/while
}

# ── s24: stmt_list → statement SEMICOLON . stmt_list ──────────
ACTION[24] = _stmt_shifts(
    id_state=27, if_state=29, while_state=30,
    begin_state=7, writeln_state=31, readln_state=32,
    epsilon_followers={'END'}
)

# ── s25: stmt_list → statement SEMICOLON stmt_list .  r15 ──────
ACTION[25] = {'END': _r(15)}

# ── s26: compound_stmt → BEGIN stmt_list END .  r14 ────────────
ACTION[26] = {t: _r(14) for t in _STMT_FOLLOW | {'DOT', '$'}}

# ── s27: statement-context ID
#   assign_stmt → ID . ASSIGN expr   (shift ASSIGN)
#   factor → ID .                    (r37 on expr-follow — handles
#                                     the case where ID is part of
#                                     a larger expression context;
#                                     but in pure statement context
#                                     we always expect ASSIGN)
# In statement context the only valid continuation of a bare ID is
# ASSIGN.  We also allow r37 on expr-follow for nested expr uses.
ACTION[27] = {
    'ASSIGN': _s(28),
    # factor→ID reductions (for when ID appears inside expressions
    # that are themselves inside statements — reached via expr states)
    **{t: _r(37) for t in _FACTOR_FOLLOW},
}

# ── s28: assign_stmt → ID ASSIGN . expr ───────────────────────
ACTION[28] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# ── s29: if_stmt → IF . condition THEN statement ──────────────
#   condition → expr rel_op expr  → parse expr first
ACTION[29] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# ── s30: while_stmt → WHILE . condition DO statement ──────────
ACTION[30] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# ── s31: write_stmt → WRITELN . LPAREN expr RPAREN ────────────
ACTION[31] = {'LPAREN': _s(71)}

# ── s32: read_stmt → READLN . LPAREN ID RPAREN ────────────────
ACTION[32] = {'LPAREN': _s(74)}

# ── Expression states (shared across all expression contexts) ──
# s33: term (just arrived, before any expr context is decided)
#   term → term . STAR factor   → shift
#   term → term . SLASH factor  → shift
#   expr → term .               → r33 on FOLLOW(expr) ∪ {PLUS, MINUS}
#     (PLUS/MINUS: reduce term first, then the expr state handles the shift)
_expr_term_reduce = {t: _r(33) for t in _EXPR_FOLLOW | {'PLUS', 'MINUS'}}
ACTION[33] = {
    **_expr_term_reduce,
    'STAR':  _s(42),
    'SLASH': _s(43),
}

# s34: term → factor .  r36
# s34: term → factor .  r36  (reduce on everything factor can follow, incl STAR/SLASH)
ACTION[34] = {t: _r(36) for t in _FACTOR_FOLLOW}

# s35: factor → ID .  r37
ACTION[35] = {t: _r(37) for t in _FACTOR_FOLLOW}

# s36: factor → NUMBER .  r38
ACTION[36] = {t: _r(38) for t in _FACTOR_FOLLOW}

# s37: factor → LPAREN . expr RPAREN
ACTION[37] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# s38: factor → TRUE .   r40
ACTION[38] = {t: _r(40) for t in _FACTOR_FOLLOW}

# s39: factor → FALSE .  r41
ACTION[39] = {t: _r(41) for t in _FACTOR_FOLLOW}

# s40: expr (complete, inside assign rhs / general)
#   expr → expr . PLUS term
#   expr → expr . MINUS term
#   reduce r33 on FOLLOW(expr) except PLUS/MINUS
# (this state is reached after GOTO(assign-rhs-context, expr))
# We use s40 for "expr after ASSIGN" — the assign completes
ACTION[40] = {
    'PLUS':  _s(46),
    'MINUS': _s(47),
    **{t: _r(33) for t in _EXPR_FOLLOW if t not in ('PLUS','MINUS')},
}
# Actually s40 is the expr state in assign context.
# assign_stmt → ID ASSIGN expr .  → reduce r24 on FOLLOW(assign_stmt)
# We handle this by having a dedicated assign-expr goto state (s41):

# s41: assign_stmt → ID ASSIGN expr .
#   Also: expr → expr . PLUS term  /  expr → expr . MINUS term
#   r24 on FOLLOW(assign_stmt) = {SEMICOLON, END, ELSE, $}
ACTION[41] = {
    'PLUS':      _s(46),
    'MINUS':     _s(47),
    **{t: _r(24) for t in _STMT_FOLLOW},
}

# s42: term → term STAR . factor
ACTION[42] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# s43: term → term SLASH . factor
ACTION[43] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# s44: term → term STAR factor .  r34
ACTION[44] = {t: _r(34) for t in _TERM_FOLLOW}

# s45: term → term SLASH factor .  r35
ACTION[45] = {t: _r(35) for t in _TERM_FOLLOW}

# s46: expr → expr PLUS . term
ACTION[46] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# s47: expr → expr MINUS . term
ACTION[47] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# s48: expr → expr PLUS term .  r31
ACTION[48] = {
    **{t: _r(31) for t in _EXPR_FOLLOW},
    'STAR':  _s(42),
    'SLASH': _s(43),
}

# s49: expr → expr MINUS term .  r32
ACTION[49] = {
    **{t: _r(32) for t in _EXPR_FOLLOW},
    'STAR':  _s(42),
    'SLASH': _s(43),
}

# s50: factor → LPAREN expr . RPAREN
#   also  expr → expr . PLUS term / . MINUS term
ACTION[50] = {
    'RPAREN': _s(51),
    'PLUS':   _s(46),
    'MINUS':  _s(47),
}

# s51: factor → LPAREN expr RPAREN .  r39
ACTION[51] = {t: _r(39) for t in _FACTOR_FOLLOW}

# ── condition states ───────────────────────────────────────────
# s52: condition-expr (first expr in condition, after IF)
#   condition → expr . rel_op expr
#   expr → expr . PLUS term / . MINUS term
_rel_ops = {'EQ': _s(57), 'NEQ': _s(58), 'LT': _s(59),
            'GT': _s(60), 'LE': _s(61), 'GE': _s(62)}
ACTION[52] = {
    'PLUS':  _s(46),
    'MINUS': _s(47),
    **_rel_ops,
}

# s53: condition-expr (first expr in condition, after WHILE)
ACTION[53] = {
    'PLUS':  _s(46),
    'MINUS': _s(47),
    **_rel_ops,
}

# s54: condition → expr rel_op . expr  (second expr in condition)
ACTION[54] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# s55: condition → expr rel_op expr .  r30
#   (follow(condition) = {THEN, DO})
#   but also handle +/- for the second expr
ACTION[55] = {
    'THEN':  _r(30),
    'DO':    _r(30),
    'PLUS':  _s(46),
    'MINUS': _s(47),
}

# ── rel_op states ──────────────────────────────────────────────
# Each reduce to rel_op, then GOTO → s54 (condition rhs)
_rel_op_follow = {'ID', 'NUMBER', 'LPAREN', 'TRUE', 'FALSE'}  # FOLLOW(rel_op)
ACTION[57] = {t: _r(42) for t in _rel_op_follow}  # rel_op → EQ
ACTION[58] = {t: _r(43) for t in _rel_op_follow}  # rel_op → NEQ
ACTION[59] = {t: _r(44) for t in _rel_op_follow}  # rel_op → LT
ACTION[60] = {t: _r(45) for t in _rel_op_follow}  # rel_op → GT
ACTION[61] = {t: _r(46) for t in _rel_op_follow}  # rel_op → LE
ACTION[62] = {t: _r(47) for t in _rel_op_follow}  # rel_op → GE

# ── if/while condition-done states ────────────────────────────
# s63: if_stmt → IF condition . THEN statement
ACTION[63] = {'THEN': _s(65)}

# s64: while_stmt → WHILE condition . DO statement
ACTION[64] = {'DO': _s(66)}

# s65: if_stmt → IF condition THEN . statement
ACTION[65] = _stmt_shifts(
    id_state=27, if_state=29, while_state=30,
    begin_state=7, writeln_state=31, readln_state=32,
    epsilon_followers={'SEMICOLON', 'END', 'ELSE'}
)

# s66: while_stmt → WHILE condition DO . statement
ACTION[66] = _stmt_shifts(
    id_state=27, if_state=29, while_state=30,
    begin_state=7, writeln_state=31, readln_state=32,
    epsilon_followers={'SEMICOLON', 'END', 'ELSE'}
)

# s67: if_stmt → IF condition THEN statement .
#   r25 on FOLLOW(if_stmt) \ {ELSE}
#   shift ELSE → s69
ACTION[67] = {
    'ELSE':      _s(69),
    'SEMICOLON': _r(25),
    'END':       _r(25),
    '$':         _r(25),
}

# s68: while_stmt → WHILE condition DO statement .  r27
ACTION[68] = {t: _r(27) for t in _STMT_FOLLOW}

# s69: if_stmt → IF condition THEN statement ELSE . statement
ACTION[69] = _stmt_shifts(
    id_state=27, if_state=29, while_state=30,
    begin_state=7, writeln_state=31, readln_state=32,
    epsilon_followers={'SEMICOLON', 'END', 'ELSE'}
)

# s70: if_stmt → IF condition THEN statement ELSE statement .  r26
ACTION[70] = {t: _r(26) for t in _STMT_FOLLOW}

# ── write/read states ──────────────────────────────────────────
# s71: write_stmt → WRITELN LPAREN . expr RPAREN
ACTION[71] = {
    'ID':     _s(35),
    'NUMBER': _s(36),
    'LPAREN': _s(37),
    'TRUE':   _s(38),
    'FALSE':  _s(39),
}

# s72: write_stmt → WRITELN LPAREN expr . RPAREN
ACTION[72] = {
    'RPAREN': _s(73),
    'PLUS':   _s(46),
    'MINUS':  _s(47),
}

# s73: write_stmt → WRITELN LPAREN expr RPAREN .  r28
ACTION[73] = {t: _r(28) for t in _STMT_FOLLOW}

# s74: read_stmt → READLN LPAREN . ID RPAREN
ACTION[74] = {'ID': _s(75)}

# s75: read_stmt → READLN LPAREN ID . RPAREN
ACTION[75] = {'RPAREN': _s(76)}

# s76: read_stmt → READLN LPAREN ID RPAREN .  r29
ACTION[76] = {t: _r(29) for t in _STMT_FOLLOW}

# s100: accept state (after DOT)
ACTION[100] = {'$': 'acc', 'EOF': 'acc'}

# ──────────────────────────────────────────────────────────────
# GOTO TABLE
# {state: {non_terminal: next_state}}
# ──────────────────────────────────────────────────────────────
GOTO = {
    # s0: S' → program
    0: {'program': 5},   # but we never goto program; s0 only shifts PROGRAM

    # s3: after PROGRAM ID SEMICOLON — block, declarations
    3: {
        'declarations': 4,
        'block':        5,
    },

    # s4: block → declarations . compound_stmt
    4: {'compound_stmt': 5},   # 5 = "block done, expect DOT"  — actually:
    # Wait: s5 is "program → ... block . DOT" so GOTO(3, block) = 5
    # But GOTO(4, compound_stmt) should go to "block → declarations compound_stmt ."
    # Let's use s80 for "block complete"

    # Renumber: s5 = "program → PROGRAM ID SEMICOLON block . DOT"
    # GOTO(3, block) = 5  ✓
    # GOTO(4, compound_stmt) = 80  (block → declarations compound_stmt .)
    # Then r2 on DOT → reduces to block → goto s5 in s3
    # This gets complex; simpler: use s5 for BOTH and have s5 be the
    # "block complete" state that then lets s3 go to s5, and s3's
    # goto-after-reduce-2 puts us back to... Actually the augmented grammar
    # handles this automatically through the goto chain. Let's be explicit:

    # ── s3 goto ──
    # (already listed above, but let's redo cleanly below)
}

# Rebuild GOTO properly ─────────────────────────────────────────

GOTO = {
    # s0
    0: {},   # no non-terminal gotos needed from s0 (only shifts)

    # s3: PROGRAM ID SEMICOLON seen; waiting for block
    3: {
        'declarations': 4,
        'block':        5,
    },

    # s4: declarations seen; waiting for compound_stmt
    4: {
        'compound_stmt': 80,   # s80 = block → declarations compound_stmt .
    },

    # s6: VAR seen; waiting for var_list
    6: {
        'var_list':  8,
        'var_decl':  9,
        'id_list':   10,
    },

    # s7: BEGIN seen; waiting for stmt_list, statement, ...
    7: {
        'stmt_list':    22,
        'statement':    23,
        'assign_stmt':  81,   # statement → assign_stmt .  (reduce r17)
        'if_stmt':      82,   # statement → if_stmt .      (reduce r18)
        'while_stmt':   83,   # statement → while_stmt .   (reduce r19)
        'compound_stmt':84,   # statement → compound_stmt . (reduce r20)
        'write_stmt':   85,   # statement → write_stmt .   (reduce r21)
        'read_stmt':    86,   # statement → read_stmt .    (reduce r22)
    },

    # s9: var_decl seen; waiting for var_list
    9: {
        'var_list':  21,
        'var_decl':  9,
        'id_list':   10,
    },

    # s12: ID COMMA seen; waiting for id_list
    12: {
        'id_list': 13,
    },

    # s24: statement SEMICOLON seen; waiting for stmt_list
    24: {
        'stmt_list':    25,
        'statement':    23,
        'assign_stmt':  81,
        'if_stmt':      82,
        'while_stmt':   83,
        'compound_stmt':84,
        'write_stmt':   85,
        'read_stmt':    86,
    },

    # s28: ID ASSIGN seen; waiting for expr
    28: {
        'expr':   41,
        'term':   33,
        'factor': 34,
    },

    # s29: IF seen; waiting for condition (= expr rel_op expr)
    29: {
        'expr':   52,
        'term':   33,
        'factor': 34,
    },

    # s30: WHILE seen; waiting for condition
    30: {
        'expr':   53,
        'term':   33,
        'factor': 34,
    },

    # s37: LPAREN seen; waiting for expr
    37: {
        'expr':   50,
        'term':   33,
        'factor': 34,
    },

    # s42: term STAR seen; waiting for factor
    42: {'factor': 44},

    # s43: term SLASH seen; waiting for factor
    43: {'factor': 45},

    # s46: expr PLUS seen; waiting for term
    46: {
        'term':   48,
        'factor': 34,
    },

    # s47: expr MINUS seen; waiting for term
    47: {
        'term':   49,
        'factor': 34,
    },

    # s52: IF expr seen; waiting for rel_op (then second expr)
    52: {'rel_op': 54},

    # s53: WHILE expr seen; waiting for rel_op
    53: {'rel_op': 54},

    # s54: rel_op seen; waiting for second expr in condition
    54: {
        'expr':   55,
        'term':   33,
        'factor': 34,
    },

    # s55: condition second expr; rel_op shifts go here too
    # (PLUS/MINUS handled in ACTION[55] → shift to s46/s47)
    # After those reduce back to expr, we're still in s55 context
    # Actually when we reduce expr PLUS term → expr, we pop 3 and
    # goto(s54, expr) = s55. That's correct.

    # s63: IF condition seen → THEN
    # (condition reduces here via GOTO(29, condition) = 63)

    # s64: WHILE condition seen → DO

    # s65: IF condition THEN seen → statement
    65: {
        'statement':    67,
        'assign_stmt':  81,
        'if_stmt':      82,
        'while_stmt':   83,
        'compound_stmt':84,
        'write_stmt':   85,
        'read_stmt':    86,
    },

    # s66: WHILE condition DO seen → statement
    66: {
        'statement':    68,
        'assign_stmt':  81,
        'if_stmt':      82,
        'while_stmt':   83,
        'compound_stmt':84,
        'write_stmt':   85,
        'read_stmt':    86,
    },

    # s69: IF condition THEN statement ELSE seen → statement
    69: {
        'statement':    70,
        'assign_stmt':  81,
        'if_stmt':      82,
        'while_stmt':   83,
        'compound_stmt':84,
        'write_stmt':   85,
        'read_stmt':    86,
    },

    # s71: WRITELN LPAREN seen → expr
    71: {
        'expr':   72,
        'term':   33,
        'factor': 34,
    },
}

# ──────────────────────────────────────────────────────────────
# Extra states: statement non-terminal wrappers
# These states are "statement → X ." and reduce immediately.
# ──────────────────────────────────────────────────────────────
ACTION[80] = {t: _r(2) for t in {'DOT', '$'}}   # block → declarations compound_stmt .  r2

# statement → assign_stmt .  r17
ACTION[81] = {t: _r(17) for t in _STMT_FOLLOW}
# statement → if_stmt .      r18
ACTION[82] = {t: _r(18) for t in _STMT_FOLLOW}
# statement → while_stmt .   r19
ACTION[83] = {t: _r(19) for t in _STMT_FOLLOW}
# statement → compound_stmt . r20
ACTION[84] = {t: _r(20) for t in _STMT_FOLLOW | {'DOT', '$'}}
# statement → write_stmt .   r21
ACTION[85] = {t: _r(21) for t in _STMT_FOLLOW}
# statement → read_stmt .    r22
ACTION[86] = {t: _r(22) for t in _STMT_FOLLOW}

# ──────────────────────────────────────────────────────────────
# GOTO entries for condition non-terminal
# GOTO(29, condition) = 63  (if_stmt → IF condition . THEN)
# GOTO(30, condition) = 64  (while_stmt → WHILE condition . DO)
# ──────────────────────────────────────────────────────────────
GOTO[29]['condition'] = 63
GOTO[30]['condition'] = 64

# ──────────────────────────────────────────────────────────────
# GOTO for var_decl internals:
#   s14: id_list COLON seen → type → s19
#   s19: type seen → SEMICOLON → s20 (r7)
# ──────────────────────────────────────────────────────────────
GOTO[14] = {'type': 19}

# ──────────────────────────────────────────────────────────────
# GOTO for compound_stmt in statement contexts
# ──────────────────────────────────────────────────────────────
for _st in (7, 24, 65, 66, 69):
    if _st not in GOTO:
        GOTO[_st] = {}
    GOTO[_st]['compound_stmt'] = 84

# ──────────────────────────────────────────────────────────────
# GOTO for statement non-terminal from stmt-list contexts
# After reducing statement, go to s23
# ──────────────────────────────────────────────────────────────
# (already in GOTO[7], GOTO[24]; ensure GOTO[65/66/69] have statement)

# ──────────────────────────────────────────────────────────────
# GOTO for term/factor from within term-mul states (s42, s43)
# and PLUS/MINUS states (s46, s47) — these are already set above.
# Also need factor→term GOTO for s46/s47:
# ──────────────────────────────────────────────────────────────
# GOTO[46] already has term and factor entries.
# GOTO[47] already has term and factor entries.

# ──────────────────────────────────────────────────────────────
# LRParser class
# ──────────────────────────────────────────────────────────────

class LRParser:
    def __init__(self, lexer, error_handler: ErrorHandler):
        self._lexer  = lexer
        self._errors = error_handler

    def _token_type(self, tok):
        """Normalise token type to the terminal names used in the table."""
        if tok.type == TokenType.REAL_NUM:
            return 'NUMBER'
        if tok.type == TokenType.CHAR_CONST:
            return 'NUMBER'   # treat char literal as a factor
        if tok.type == TokenType.EOF:
            return '$'
        return tok.type

    def parse(self, print_trace: bool = True):
        print("\n" + "="*70)
        print("  LR PARSER  (SLR1)  -  Shift-Reduce Algorithm")
        print("="*70)

        tokens = self._lexer.get_all_tokens()
        t_idx  = 0

        state_stack  = [0]
        symbol_stack = ['$']

        if print_trace:
            hdr = f"  {'STATES':<25} {'SYMBOLS':<30} {'INPUT':<14} ACTION"
            print(f"\n{hdr}")
            print("  " + "-"*80)

        max_steps = 5000
        steps     = 0

        while True:
            steps += 1
            if steps > max_steps:
                self._errors.syntax_error(0, 0,
                    "LR parser exceeded step limit (possible infinite loop)")
                break

            state = state_stack[-1]
            tok   = tokens[t_idx]
            t     = self._token_type(tok)

            action_row = ACTION.get(state, {})
            action     = action_row.get(t)

            if print_trace:
                st_str  = str(state_stack[-6:])
                sy_str  = str(symbol_stack[-5:])
                in_str  = (tok.lexeme or t)[:12]
                act_str = str(action)[:22]
                print(f"  {st_str:<27} {sy_str:<30} {in_str:<14} {act_str}")

            # ── No action found ────────────────────────────────
            if action is None:
                # Check accept condition
                if t == '$' and state == 100:
                    print("\n  *** ACCEPT ***")
                    break
                if t == '$' and 'acc' in action_row.values():
                    print("\n  *** ACCEPT ***")
                    break

                self._errors.syntax_error(
                    tok.line, tok.col,
                    f"Unexpected token '{tok.lexeme}' ({t}) in state {state}"
                )
                # Panic-mode recovery: skip tokens until we find something
                # in the current state's action row, or a synchronisation token
                sync_tokens = {'SEMICOLON', 'END', 'BEGIN', 'DOT', '$'}
                while t not in action_row and t not in sync_tokens:
                    t_idx = min(t_idx + 1, len(tokens) - 1)
                    tok   = tokens[t_idx]
                    t     = self._token_type(tok)
                if t == '$':
                    break
                continue

            # ── Accept ─────────────────────────────────────────
            if action == 'acc':
                print("\n  *** ACCEPT ***")
                break

            kind, val = action

            # ── Shift ──────────────────────────────────────────
            if kind == 's':
                state_stack.append(val)
                symbol_stack.append(t)
                t_idx = min(t_idx + 1, len(tokens) - 1)

            # ── Reduce ─────────────────────────────────────────
            elif kind == 'r':
                lhs, rhs = PRODUCTIONS[val]
                pop_n    = len(rhs)
                if pop_n > 0:
                    state_stack  = state_stack[:-pop_n]
                    symbol_stack = symbol_stack[:-pop_n]

                top_state  = state_stack[-1]
                goto_row   = GOTO.get(top_state, {})
                next_state = goto_row.get(lhs)

                if next_state is None:
                    # This can happen legitimately for the wrapper states
                    # (81-86) which reduce statement → X; after that we
                    # need GOTO(top, 'statement') = 23 or similar.
                    # Try one level up.
                    self._errors.syntax_error(
                        tok.line, tok.col,
                        f"No GOTO for ({top_state}, {lhs}) — "
                        f"reduce by prod {val}"
                    )
                    break

                state_stack.append(next_state)
                symbol_stack.append(lhs)

        if not self._errors.has_errors():
            print("\n  LR parse completed successfully.")
        print("="*70 + "\n")


# ──────────────────────────────────────────────────────────────
# Table printer
# ──────────────────────────────────────────────────────────────
def print_lr_tables():
    print("\n" + "="*60)
    print("  LR ACTION TABLE  (state, terminal → action)")
    print("="*60)
    for state in sorted(ACTION):
        for term, act in sorted(ACTION[state].items()):
            print(f"  ACTION[{state:>3}][{term:<12}] = {act}")

    print("\n" + "="*60)
    print("  LR GOTO TABLE  (state, non_terminal → state)")
    print("="*60)
    for state in sorted(GOTO):
        for nt, ns in sorted(GOTO[state].items()):
            print(f"  GOTO[{state:>3}][{nt:<20}] = {ns}")
    print("="*60 + "\n")


# ──────────────────────────────────────────────────────────────
# Standalone runner
# ──────────────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    from lexer import Lexer
    if len(sys.argv) < 2:
        print("Usage: python lr_parser.py <source_file>")
        sys.exit(1)
    with open(sys.argv[1]) as f:
        src = f.read()
    from error_handler import ErrorHandler
    eh = ErrorHandler()
    lx = Lexer(src)
    print_lr_tables()
    p  = LRParser(lx, eh)
    p.parse(print_trace=True)
    eh.print_summary()