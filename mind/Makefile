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
test: build/learner build/box_test build/invariants build/trace build/hired build/hiring_test build/trust build/trust_test
	build/box_test
	python3 -c 'import pathlib, subprocess; subprocess.run(["build/invariants"],input=pathlib.Path("core/mind.c").read_bytes()[:512],stdout=subprocess.PIPE,check=True,timeout=10)'
	python3 -c 'import pathlib, subprocess; subprocess.run(["build/hiring_test"],input=pathlib.Path("core/mind.c").read_bytes()[:512],stdout=subprocess.PIPE,check=True,timeout=10)'
	python3 -c 'import subprocess; subprocess.run(["build/trust_test"],input=b"",stdout=subprocess.PIPE,check=True,timeout=10)'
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

HIRING = $(BASE) hiring/router.c
HIRING_HEADERS = $(HEADERS) hiring/router.h
build/hired: $(HIRING) hiring/worker.c $(HIRING_HEADERS) | build
	$(CC) $(CFLAGS) -Ihiring $(HIRING) hiring/worker.c -lm -o $@
build/hiring_test: $(HIRING) tests/hiring_test.c $(HIRING_HEADERS) | build
	$(CC) $(CFLAGS) -Ihiring $(HIRING) tests/hiring_test.c -lm -o $@
.PHONY: hiring-prove hiring-run
hiring-prove: build/learner build/hired build/hiring_test build/box_test
	python3 -m hiring.controls
hiring-run: build/hired
	python3 -m hiring.run
build/hiring_rate: $(HIRING) tests/hiring_rate.c $(HIRING_HEADERS) | build
	$(CC) $(CFLAGS) -Ihiring $(HIRING) tests/hiring_rate.c -lm -o $@

.PHONY: hiring-speed
hiring-speed: build/rate build/hiring_rate
	python3 -m hiring.speed

TRUST = $(HIRING) trust/gate.c trust/twin.c
TRUST_FLAGS = $(CFLAGS) -Ihiring -Itrust
TRUST_HEADERS = $(HIRING_HEADERS) trust/gate.h trust/twin.h
build/trust: $(TRUST) trust/worker.c $(TRUST_HEADERS) | build
	$(CC) $(TRUST_FLAGS) $(TRUST) trust/worker.c -lm -o $@
build/trust_test: $(TRUST) tests/trust_test.c $(TRUST_HEADERS) | build
	$(CC) $(TRUST_FLAGS) $(TRUST) tests/trust_test.c -lm -o $@
build/trust_rate: $(TRUST) tests/trust_rate.c $(TRUST_HEADERS) | build
	$(CC) $(TRUST_FLAGS) $(TRUST) tests/trust_rate.c -lm -o $@

.PHONY: trust-screen trust-prove trust-run trust-speed
trust-screen: build/trace
	python3 -m trust.screen
trust-prove: build/trust build/trust_test build/trace
	python3 -m trust.controls
trust-run: build/trust
	python3 -m trust.run
trust-speed: build/trust_rate build/hiring_rate
	python3 -m trust.speed
