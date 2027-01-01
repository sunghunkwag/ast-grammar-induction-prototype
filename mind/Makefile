CC ?= cc
CFLAGS ?= -std=c11 -O3 -Wall -Wextra -Werror -ffp-contract=off -march=x86-64-v2 -Icore
BASE = core/mind.c core/box.c
HEADERS = core/mind.h core/box.h
export TMPDIR := $(CURDIR)/build

.PHONY: all test data clean
all: build/learner
build:
	mkdir -p build
build/learner: $(BASE) core/worker.c $(HEADERS) | build
	$(CC) $(CFLAGS) $(BASE) core/worker.c -o $@
build/trace: $(BASE) core/worker.c $(HEADERS) | build
	$(CC) $(CFLAGS) -DORACLE_TRACE $(BASE) core/worker.c -o $@
build/box_test: core/box.c tests/box_test.c core/box.h | build
	$(CC) $(CFLAGS) core/box.c tests/box_test.c -o $@
data:
	python3 worlds/fetch.py
test: build/learner build/box_test build/invariants build/trace
	build/box_test
	python3 -c 'import pathlib, subprocess; subprocess.run(["build/invariants"],input=pathlib.Path("core/mind.c").read_bytes()[:512],stdout=subprocess.PIPE,check=True,timeout=10)'
	python3 -m unittest discover -s tests -v
clean:
	rm -rf build
build/rate: $(BASE) tests/rate.c $(HEADERS) | build
	$(CC) $(CFLAGS) $(BASE) tests/rate.c -o $@
build/invariants: $(BASE) tests/invariants.c $(HEADERS) | build
	$(CC) $(CFLAGS) $(BASE) tests/invariants.c -o $@
.PHONY: prove rate compare stop
prove: build/learner build/box_test build/invariants
	build/box_test
	python3 -m judge.controls
	python3 -m judge.null_panels
rate: build/rate
	python3 -m judge.rate
compare: build/learner build/box_test
	python3 compare.py
stop:
	python3 halt.py
