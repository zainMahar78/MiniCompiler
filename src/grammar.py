"""
grammar.py
==========
Pascal Subset Grammar (BNF) used by ALL modules.

BNF Grammar (left-recursion removed, left-factored for LL(1)):

program      → PROGRAM ID ; block .
block        → declarations compound_stmt
declarations → VAR var_list | ε
var_list     → var_decl var_list | ε
var_decl     → id_list : type ;
id_list      → ID id_list_rest
id_list_rest → , ID id_list_rest | ε
type         → INTEGER | REAL | BOOLEAN | CHAR
compound_stmt→ BEGIN stmt_list END
stmt_list    → statement stmt_list_rest
stmt_list_rest→ ; statement stmt_list_rest | ε
statement    → assign_stmt
             | if_stmt
             | while_stmt
             | compound_stmt
             | write_stmt
             | read_stmt
             | ε
assign_stmt  → ID := expr
if_stmt      → IF condition THEN statement else_part
else_part    → ELSE statement | ε
while_stmt   → WHILE condition DO statement
write_stmt   → WRITELN ( expr )
read_stmt    → READLN ( ID )
condition    → expr rel_op expr
rel_op       → = | <> | < | > | <= | >=
expr         → term expr_rest
expr_rest    → + term expr_rest | - term expr_rest | ε
term         → factor term_rest
term_rest    → * factor term_rest | / factor term_rest | ε
factor       → ID | NUMBER | ( expr ) | TRUE | FALSE
"""

# Pascal Keywords
KEYWORDS = {
    'program', 'var', 'begin', 'end', 'integer', 'real',
    'boolean', 'char', 'if', 'then', 'else', 'while',
    'do', 'writeln', 'readln', 'true', 'false', 'div', 'mod', 'not'
}

# Token types
class TokenType:
    # Literals
    ID         = 'ID'
    NUMBER     = 'NUMBER'
    REAL_NUM   = 'REAL_NUM'
    CHAR_CONST = 'CHAR_CONST'

    # Keywords
    PROGRAM  = 'PROGRAM'
    VAR      = 'VAR'
    BEGIN    = 'BEGIN'
    END      = 'END'
    INTEGER  = 'INTEGER'
    REAL     = 'REAL'
    BOOLEAN  = 'BOOLEAN'
    CHAR     = 'CHAR'
    IF       = 'IF'
    THEN     = 'THEN'
    ELSE     = 'ELSE'
    WHILE    = 'WHILE'
    DO       = 'DO'
    WRITELN  = 'WRITELN'
    READLN   = 'READLN'
    TRUE     = 'TRUE'
    FALSE    = 'FALSE'
    DIV      = 'DIV'
    MOD      = 'MOD'
    NOT      = 'NOT'

    # Operators
    PLUS     = 'PLUS'       # +
    MINUS    = 'MINUS'      # -
    STAR     = 'STAR'       # *
    SLASH    = 'SLASH'      # /
    ASSIGN   = 'ASSIGN'     # :=
    EQ       = 'EQ'         # =
    NEQ      = 'NEQ'        # <>
    LT       = 'LT'         # <
    GT       = 'GT'         # >
    LE       = 'LE'         # <=
    GE       = 'GE'         # >=

    # Punctuation
    LPAREN   = 'LPAREN'     # (
    RPAREN   = 'RPAREN'     # )
    SEMICOLON= 'SEMICOLON'  # ;
    COLON    = 'COLON'      # :
    COMMA    = 'COMMA'      # ,
    DOT      = 'DOT'        # .

    # Special
    EOF      = 'EOF'
    ERROR    = 'ERROR'

# FIRST sets for the grammar non-terminals
FIRST = {
    'program'       : {'PROGRAM'},
    'block'         : {'VAR', 'BEGIN'},
    'declarations'  : {'VAR'},
    'var_list'      : {'ID'},
    'var_decl'      : {'ID'},
    'id_list'       : {'ID'},
    'id_list_rest'  : {',', 'ε'},
    'type'          : {'INTEGER', 'REAL', 'BOOLEAN', 'CHAR'},
    'compound_stmt' : {'BEGIN'},
    'stmt_list'     : {'ID', 'IF', 'WHILE', 'BEGIN', 'WRITELN', 'READLN', 'ε'},
    'stmt_list_rest': {';', 'ε'},
    'statement'     : {'ID', 'IF', 'WHILE', 'BEGIN', 'WRITELN', 'READLN', 'ε'},
    'assign_stmt'   : {'ID'},
    'if_stmt'       : {'IF'},
    'else_part'     : {'ELSE', 'ε'},
    'while_stmt'    : {'WHILE'},
    'write_stmt'    : {'WRITELN'},
    'read_stmt'     : {'READLN'},
    'condition'     : {'ID', 'NUMBER', 'LPAREN', 'TRUE', 'FALSE'},
    'rel_op'        : {'EQ', 'NEQ', 'LT', 'GT', 'LE', 'GE'},
    'expr'          : {'ID', 'NUMBER', 'LPAREN', 'TRUE', 'FALSE'},
    'expr_rest'     : {'PLUS', 'MINUS', 'ε'},
    'term'          : {'ID', 'NUMBER', 'LPAREN', 'TRUE', 'FALSE'},
    'term_rest'     : {'STAR', 'SLASH', 'ε'},
    'factor'        : {'ID', 'NUMBER', 'LPAREN', 'TRUE', 'FALSE'},
}

# FOLLOW sets
FOLLOW = {
    'program'       : {'$'},
    'block'         : {'.'},
    'declarations'  : {'BEGIN'},
    'var_list'      : {'BEGIN'},
    'var_decl'      : {'ID', 'BEGIN'},
    'id_list'       : {':'},
    'id_list_rest'  : {':'},
    'type'          : {';'},
    'compound_stmt' : {'.', 'ELSE', ';', 'END', '$'},
    'stmt_list'     : {'END'},
    'stmt_list_rest': {'END'},
    'statement'     : {';', 'END', 'ELSE'},
    'assign_stmt'   : {';', 'END', 'ELSE'},
    'if_stmt'       : {';', 'END', 'ELSE'},
    'else_part'     : {';', 'END', 'ELSE'},
    'while_stmt'    : {';', 'END', 'ELSE'},
    'write_stmt'    : {';', 'END', 'ELSE'},
    'read_stmt'     : {';', 'END', 'ELSE'},
    'condition'     : {'THEN', 'DO'},
    'rel_op'        : {'ID', 'NUMBER', 'LPAREN', 'TRUE', 'FALSE'},
    'expr'          : {'EQ','NEQ','LT','GT','LE','GE','THEN','DO','RPAREN',';','END','ELSE'},
    'expr_rest'     : {'EQ','NEQ','LT','GT','LE','GE','THEN','DO','RPAREN',';','END','ELSE'},
    'term'          : {'PLUS','MINUS','EQ','NEQ','LT','GT','LE','GE','THEN','DO','RPAREN',';','END','ELSE'},
    'term_rest'     : {'PLUS','MINUS','EQ','NEQ','LT','GT','LE','GE','THEN','DO','RPAREN',';','END','ELSE'},
    'factor'        : {'STAR','SLASH','PLUS','MINUS','EQ','NEQ','LT','GT','LE','GE','THEN','DO','RPAREN',';','END','ELSE'},
}
