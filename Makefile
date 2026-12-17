CFLAGS ?= -O2 -Wall -Wextra -Wpedantic -std=c11
.PHONY: all test
all: build/serial build/concur

build/%: walk/%.c walk/walk.h
	mkdir -p build
	$(CC) $(CFLAGS) $< -o $@

test: all
	python3 -m unittest discover -s tests -v
