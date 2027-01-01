# Keep the previous native builds and protocol hashes intact.
include Makefile
build/lens_screen: $(TRUST) $(TRUST_HEADERS) lens/observer.c lens/observer_main.c | build
	$(CC) $(TRUST_FLAGS) $(TRUST) lens/observer.c lens/observer_main.c -lm -o $@

LENS = $(TRUST) lens/route.c
LENS_HEADERS = $(TRUST_HEADERS) lens/route.h
LENS_FLAGS = $(TRUST_FLAGS) -Ilens
build/lens: $(LENS) $(LENS_HEADERS) lens/worker.c | build
	$(CC) $(LENS_FLAGS) $(filter-out trust/twin.c,$(LENS)) lens/worker.c -lm -o $@
build/lens_test: $(LENS) $(LENS_HEADERS) tests/lens_test.c | build
	$(CC) $(LENS_FLAGS) $(LENS) tests/lens_test.c -lm -o $@
build/lens_rate: $(LENS) $(LENS_HEADERS) tests/lens_rate.c | build
	$(CC) $(LENS_FLAGS) $(LENS) tests/lens_rate.c -lm -o $@
.PHONY: lens-test lens-prove lens-run
lens-test: test build/lens_test build/lens_screen build/lens
	python3 -c 'import subprocess; subprocess.run(["build/lens_test"],input=b"",stdout=subprocess.PIPE,check=True,timeout=10)'
lens-prove: build/lens_test build/lens_screen build/lens
	python3 -m lens.controls
lens-run: build/lens
	python3 -m lens.run
