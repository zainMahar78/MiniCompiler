"""
symbol_table.py  –  Symbol Table Manager (Lab 7 Extended)
==========================================================
* Hash-based table for fast lookup.
* Supports insert, lookup, delete.
* Stores: name, kind, type, scope_level, line.
* Handles nested scopes using a stack of tables.
"""


# ──────────────────────────────────────────────
# Symbol Entry
# ──────────────────────────────────────────────
class Symbol:
    def __init__(self, name, kind, sym_type, scope_level, line):
        self.name        = name          # identifier name
        self.kind        = kind          # 'variable' | 'constant' | 'function' | 'array'
        self.sym_type    = sym_type      # 'integer' | 'real' | 'boolean' | 'char'
        self.scope_level = scope_level   # 0 = global, 1 = inside begin..end, etc.
        self.line        = line          # source line where declared

    def __repr__(self):
        return (f"Symbol(name='{self.name}', kind='{self.kind}', "
                f"type='{self.sym_type}', scope={self.scope_level}, line={self.line})")


# ──────────────────────────────────────────────
# Single scope (one hash table)
# ──────────────────────────────────────────────
class Scope:
    def __init__(self, level: int):
        self.level = level
        self._table: dict[str, Symbol] = {}

    def insert(self, sym: Symbol) -> bool:
        """Return False if already declared in this scope."""
        key = sym.name.lower()
        if key in self._table:
            return False
        self._table[key] = sym
        return True

    def lookup(self, name: str):
        return self._table.get(name.lower())

    def delete(self, name: str) -> bool:
        key = name.lower()
        if key in self._table:
            del self._table[key]
            return True
        return False

    def all_symbols(self):
        return list(self._table.values())


# ──────────────────────────────────────────────
# Symbol Table Manager
# ──────────────────────────────────────────────
class SymbolTable:
    def __init__(self):
        self._scopes: list[Scope] = []
        self.enter_scope()          # global scope (level 0)

    # ── Scope management ─────────────────────
    def enter_scope(self):
        level = len(self._scopes)
        self._scopes.append(Scope(level))

    def exit_scope(self):
        if len(self._scopes) > 1:
            self._scopes.pop()

    def current_level(self) -> int:
        return len(self._scopes) - 1

    # ── Core operations ───────────────────────
    def insert(self, name, kind, sym_type, line) -> bool:
        sym = Symbol(name, kind, sym_type, self.current_level(), line)
        return self._scopes[-1].insert(sym)

    def lookup(self, name: str):
        """Search from innermost scope outward."""
        for scope in reversed(self._scopes):
            sym = scope.lookup(name)
            if sym:
                return sym
        return None

    def lookup_current_scope(self, name: str):
        return self._scopes[-1].lookup(name)

    def delete(self, name: str) -> bool:
        return self._scopes[-1].delete(name)

    # ── Display ──────────────────────────────
    def dump(self):
        print("\n" + "="*65)
        print("  SYMBOL TABLE DUMP")
        print("="*65)
        print(f"  {'NAME':<15} {'KIND':<12} {'TYPE':<10} {'SCOPE':<6} {'LINE'}")
        print("-"*65)
        for scope in self._scopes:
            for sym in scope.all_symbols():
                print(f"  {sym.name:<15} {sym.kind:<12} {sym.sym_type:<10} "
                      f"{sym.scope_level:<6} {sym.line}")
        print("="*65 + "\n")

    def is_empty(self) -> bool:
        return all(len(s.all_symbols()) == 0 for s in self._scopes)


if __name__ == '__main__':
    st = SymbolTable()
    st.insert('x', 'variable', 'integer', 3)
    st.insert('y', 'variable', 'real',    4)
    st.enter_scope()
    st.insert('i', 'variable', 'integer', 7)
    st.dump()
    print("Lookup x:", st.lookup('x'))
    print("Lookup i:", st.lookup('i'))
    st.exit_scope()
    print("After exit_scope, lookup i:", st.lookup('i'))
