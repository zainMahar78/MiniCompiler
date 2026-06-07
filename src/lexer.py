"""
lexer.py  -  Lexical Analyzer (Lab 3 module)
=============================================
"""

import os
from grammar import TokenType, KEYWORDS


# ─────────────────────────────────────────────────
# Token
# ─────────────────────────────────────────────────
class Token:
    def __init__(self, type_, lexeme, line, col):
        self.type   = type_
        self.lexeme = lexeme
        self.line   = line
        self.col    = col

    def __repr__(self):
        return f"Token({self.type}, '{self.lexeme}', line={self.line}, col={self.col})"


# ─────────────────────────────────────────────────
#  Double Buffer
# ─────────────────────────────────────────────────
BUFFER_SIZE = 1024          # size of ONE half (bytes)
EOF_SENTINEL = '\x00'       # placed after last real char in each half
TOTAL_SIZE   = BUFFER_SIZE * 2

class DoubleBuffer:
    

    def __init__(self, filepath: str):
        self._file    = open(filepath, 'rb')   # binary mode - true OS I/O
        self._buf     = bytearray(TOTAL_SIZE)  # single contiguous memory block
        self._ptr     = 0                      # current read position
        self._eof     = False                  # have we seen real EOF from file?

        # Load both halves initially
        self._load_half(0)   # fill Buffer A (indices 0..1023)
        self._load_half(1)   # fill Buffer B (indices 1024..2047)

    def _load_half(self, half: int):
        
        start = half * BUFFER_SIZE
        # Read directly into a slice of the bytearray - true OS readinto()
        chunk = self._file.read(BUFFER_SIZE)

        if chunk:
            n = len(chunk)
            self._buf[start : start + n] = chunk          # copy bytes in
            self._buf[start + n] = 0                      # sentinel after data
            # Zero out rest of half (defensive)
            for i in range(start + n + 1, start + BUFFER_SIZE):
                self._buf[i] = 0
        else:
            # File exhausted - fill entire half with sentinels
            for i in range(start, start + BUFFER_SIZE):
                self._buf[i] = 0

    def next_char(self) -> str:
       
        byte = self._buf[self._ptr]

        if byte == 0:
            # Hit a sentinel - decide what to do
            if self._ptr < BUFFER_SIZE:
                # Sentinel at end of Buffer A -> reload Buffer B, jump to B start
                self._load_half(1)
                self._ptr = BUFFER_SIZE
                byte = self._buf[self._ptr]
            else:
                # Sentinel at end of Buffer B -> reload Buffer A, wrap to start
                self._load_half(0)
                self._ptr = 0
                byte = self._buf[self._ptr]

            # If still 0 after reload, we have reached true EOF
            if byte == 0:
                return EOF_SENTINEL

        self._ptr += 1
        return chr(byte)

    def peek(self) -> str:
        """Look at the next character without consuming it."""
        byte = self._buf[self._ptr]
        if byte == 0:
            return EOF_SENTINEL
        return chr(byte)

    def close(self):
        self._file.close()


# ─────────────────────────────────────────────────
# Lexer
# ─────────────────────────────────────────────────
class Lexer:
   

    def __init__(self, source):
        # Detect whether source is a file path or raw source text
        if isinstance(source, str) and os.path.isfile(source):
            self._buf       = DoubleBuffer(source)
            self._owns_file = True
        else:
            # Fallback: write source to a temp file and read it back
            # This keeps full compatibility with all parsers while
            # still exercising the real file-based double buffer.
            import tempfile
            self._tmpfile = tempfile.NamedTemporaryFile(
                mode='wb', suffix='.pas', delete=False)
            self._tmpfile.write(source.encode('utf-8'))
            self._tmpfile.flush()
            self._tmpfile.close()
            self._buf       = DoubleBuffer(self._tmpfile.name)
            self._owns_file = True
            self._tmp_path  = self._tmpfile.name

        self._line   = 1
        self._col    = 0
        self._tokens = []
        self._index  = 0
        self._tokenize()

        # Close the file after tokenising
        self._buf.close()
        # Clean up temp file if created
        if hasattr(self, '_tmp_path'):
            try:
                os.unlink(self._tmp_path)
            except OSError:
                pass

    # ── internal helpers ──────────────────────────
    def _advance(self) -> str:
        ch = self._buf.next_char()
        if ch == '\n':
            self._line += 1
            self._col   = 0
        else:
            self._col += 1
        return ch

    def _peek(self) -> str:
        return self._buf.peek()

    # ── tokenise loop ─────────────────────────────
    def _tokenize(self):
        while True:
            ch = self._advance()

            if ch == EOF_SENTINEL:
                self._tokens.append(
                    Token(TokenType.EOF, 'EOF', self._line, self._col))
                break

            # Whitespace
            if ch in ' \t\r\n':
                continue

            # { ... } comment
            if ch == '{':
                while True:
                    c = self._advance()
                    if c == '}' or c == EOF_SENTINEL:
                        break
                continue

            line, col = self._line, self._col

            # Identifiers and keywords
            if ch.isalpha() or ch == '_':
                lexeme = ch
                while self._peek().isalnum() or self._peek() == '_':
                    lexeme += self._advance()
                lower = lexeme.lower()
                upper = lexeme.upper()
                ttype = upper if lower in KEYWORDS else TokenType.ID
                self._tokens.append(Token(ttype, lexeme, line, col))
                continue

            # Numbers
            if ch.isdigit():
                lexeme = ch
                while self._peek().isdigit():
                    lexeme += self._advance()
                if self._peek() == '.':
                    lexeme += self._advance()
                    while self._peek().isdigit():
                        lexeme += self._advance()
                    self._tokens.append(
                        Token(TokenType.REAL_NUM, lexeme, line, col))
                else:
                    self._tokens.append(
                        Token(TokenType.NUMBER, lexeme, line, col))
                continue

            # Character constant 'x'
            if ch == "'":
                c       = self._advance()
                closing = self._advance()
                if closing != "'":
                    self._tokens.append(
                        Token(TokenType.ERROR,
                              "Unterminated char constant", line, col))
                else:
                    self._tokens.append(
                        Token(TokenType.CHAR_CONST, c, line, col))
                continue

            # Operators and punctuation
            if ch == '+': self._tokens.append(Token(TokenType.PLUS,      '+',  line, col)); continue
            if ch == '-': self._tokens.append(Token(TokenType.MINUS,     '-',  line, col)); continue
            if ch == '*': self._tokens.append(Token(TokenType.STAR,      '*',  line, col)); continue
            if ch == '/': self._tokens.append(Token(TokenType.SLASH,     '/',  line, col)); continue
            if ch == '(': self._tokens.append(Token(TokenType.LPAREN,    '(',  line, col)); continue
            if ch == ')': self._tokens.append(Token(TokenType.RPAREN,    ')',  line, col)); continue
            if ch == ';': self._tokens.append(Token(TokenType.SEMICOLON, ';',  line, col)); continue
            if ch == ',': self._tokens.append(Token(TokenType.COMMA,     ',',  line, col)); continue
            if ch == '.': self._tokens.append(Token(TokenType.DOT,       '.',  line, col)); continue
            if ch == '=': self._tokens.append(Token(TokenType.EQ,        '=',  line, col)); continue

            if ch == ':':
                if self._peek() == '=':
                    self._advance()
                    self._tokens.append(Token(TokenType.ASSIGN, ':=', line, col))
                else:
                    self._tokens.append(Token(TokenType.COLON,  ':',  line, col))
                continue

            if ch == '<':
                if self._peek() == '>':
                    self._advance()
                    self._tokens.append(Token(TokenType.NEQ, '<>', line, col))
                elif self._peek() == '=':
                    self._advance()
                    self._tokens.append(Token(TokenType.LE,  '<=', line, col))
                else:
                    self._tokens.append(Token(TokenType.LT,  '<',  line, col))
                continue

            if ch == '>':
                if self._peek() == '=':
                    self._advance()
                    self._tokens.append(Token(TokenType.GE, '>=', line, col))
                else:
                    self._tokens.append(Token(TokenType.GT, '>',  line, col))
                continue

            # Unknown character
            self._tokens.append(
                Token(TokenType.ERROR, f"Unknown character '{ch}'", line, col))

    # ── Parser-facing interface ────────────────────
    def next_token(self) -> Token:
        tok = self._tokens[self._index]
        if self._index < len(self._tokens) - 1:
            self._index += 1
        return tok

    def peek_token(self) -> Token:
        return self._tokens[self._index]

    def get_all_tokens(self):
        return list(self._tokens)

    def reset(self):
        self._index = 0


# ─────────────────────────────────────────────────
# Standalone runner
# ─────────────────────────────────────────────────
def run_lexer(source, print_output: bool = True) -> list:
    lexer  = Lexer(source)
    tokens = lexer.get_all_tokens()
    if print_output:
        print("\n" + "=" * 55)
        print("  LEXER OUTPUT - Token Stream")
        print("=" * 55)
        print(f"{'LINE':>5}  {'COL':>4}  {'TYPE':<15}  LEXEME")
        print("-" * 55)
        for tok in tokens:
            if tok.type != TokenType.EOF:
                print(f"{tok.line:>5}  {tok.col:>4}  {tok.type:<15}  {tok.lexeme}")
        print("-" * 55)
        print(f"  Total tokens: {len(tokens)-1}  (excluding EOF)")
        print("=" * 55 + "\n")
    return tokens


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("Usage: python lexer.py <source_file>")
        sys.exit(1)
    # Pass the file path directly - true double buffer reads from disk
    run_lexer(sys.argv[1])