# ============================================================
#  Makefile for Pascal Mini Compiler  (CS-471L)
#  Windows-compatible version
# ============================================================

PYTHON   = python
SRC      = src/compiler.py
TEST_DIR = test
OUT_DIR  = output

all: test1 test2 test3 errors test5
	@echo All tests completed. Check the output folder.

setup:
	-mkdir output 2>nul

test1: setup
	$(PYTHON) $(SRC) $(TEST_DIR)/test1_basic.pas --all > $(OUT_DIR)/test1_output.txt 2>&1

test2: setup
	$(PYTHON) $(SRC) $(TEST_DIR)/test2_control.pas --all > $(OUT_DIR)/test2_output.txt 2>&1

test3: setup
	$(PYTHON) $(SRC) $(TEST_DIR)/test3_types.pas --all > $(OUT_DIR)/test3_output.txt 2>&1

errors: setup
	$(PYTHON) $(SRC) $(TEST_DIR)/test4_errors.pas --all > $(OUT_DIR)/test4_output.txt 2>&1
test5: setup
	$(PYTHON) $(SRC) $(TEST_DIR)/test5_phrase_recovery.pas --all > $(OUT_DIR)/test5_output.txt 2>&1
lexer: setup
	$(PYTHON) $(SRC) $(TEST_DIR)/test1_basic.pas --lexer

rd: setup
	$(PYTHON) $(SRC) $(TEST_DIR)/test1_basic.pas --rd

ll1: setup
	$(PYTHON) $(SRC) $(TEST_DIR)/test1_basic.pas --ll1

lr: setup
	$(PYTHON) $(SRC) $(TEST_DIR)/test1_basic.pas --lr

run: setup
	$(PYTHON) $(SRC) $(FILE) --all

clean:
	-del /Q $(OUT_DIR)\*.txt 2>nul

.PHONY: all setup test1 test2 test3 errors test5 lexer rd ll1 lr clean run