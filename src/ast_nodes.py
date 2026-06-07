"""
ast_nodes.py  -  AST Node Definitions
"""


class ASTNode:
   

    def __init__(self, label):
        self.label    = label       # display name
        self.children = []          # child ASTNode objects

    def add(self, child):
        if child is not None:
            self.children.append(child)
        return self

    def print_tree(self, prefix="", is_last=True):
        connector = "└── " if is_last else "├── "
        print(prefix + connector + self.label)
        child_prefix = prefix + ("    " if is_last else "│   ")
        for i, child in enumerate(self.children):
            child.print_tree(child_prefix, i == len(self.children) - 1)

    def tree_string(self, prefix="", is_last=True):
        connector = "L-- " if is_last else "+-- "
        lines = [prefix + connector + self.label]
        child_prefix = prefix + ("    " if is_last else "|   ")
        for i, child in enumerate(self.children):
            lines += child.tree_string(child_prefix, i == len(self.children) - 1)
        return lines


# ── Concrete node types ───────────────────────

class ProgramNode(ASTNode):
    def __init__(self, name):
        super().__init__(f"Program: {name}")

class BlockNode(ASTNode):
    def __init__(self):
        super().__init__("Block")

class DeclarationsNode(ASTNode):
    def __init__(self):
        super().__init__("Declarations")

class VarDeclNode(ASTNode):
    def __init__(self, name, var_type, line):
        super().__init__(f"Var: {name}  [{var_type}]  (line {line})")

class CompoundStmtNode(ASTNode):
    def __init__(self):
        super().__init__("CompoundStmt")

class AssignNode(ASTNode):
    def __init__(self, name, line):
        super().__init__(f"Assign: {name} :=  (line {line})")

class IfNode(ASTNode):
    def __init__(self, line):
        super().__init__(f"If  (line {line})")

class WhileNode(ASTNode):
    def __init__(self, line):
        super().__init__(f"While  (line {line})")

class WriteNode(ASTNode):
    def __init__(self, line):
        super().__init__(f"Writeln  (line {line})")

class ReadNode(ASTNode):
    def __init__(self, name, line):
        super().__init__(f"Readln: {name}  (line {line})")

class ConditionNode(ASTNode):
    def __init__(self, op):
        super().__init__(f"Condition: {op}")

class BinOpNode(ASTNode):
    def __init__(self, op):
        super().__init__(f"BinOp: {op}")

class UnaryOpNode(ASTNode):
    def __init__(self, op):
        super().__init__(f"UnaryOp: {op}")

class IdentNode(ASTNode):
    def __init__(self, name, line):
        super().__init__(f"ID: {name}  (line {line})")

class NumberNode(ASTNode):
    def __init__(self, value):
        super().__init__(f"Number: {value}")

class BoolNode(ASTNode):
    def __init__(self, value):
        super().__init__(f"Bool: {value}")

class ThenNode(ASTNode):
    def __init__(self):
        super().__init__("Then")

class ElseNode(ASTNode):
    def __init__(self):
        super().__init__("Else")

class DoNode(ASTNode):
    def __init__(self):
        super().__init__("Do")