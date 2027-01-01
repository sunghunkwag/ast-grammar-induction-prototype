include fusion/Makefile
GEN = $(TRUST) fusion/generate.c
GEN_FLAGS = $(TRUST_FLAGS) -Ifusion
GEN_HDR = $(TRUST_HEADERS) fusion/generate.h
build/fusion: $(GEN) $(GEN_HDR) fusion/worker.c | build
	$(CC) $(GEN_FLAGS) $(filter-out trust/twin.c,$(GEN)) fusion/worker.c -lm -o $@
build/fusion_test: $(GEN) $(GEN_HDR) tests/fusion_test.c | build
	$(CC) $(GEN_FLAGS) $(GEN) tests/fusion_test.c -lm -o $@
.PHONY: synthesis-test synthesis-prove synthesis-run
synthesis-test: test build/fusion_test build/fusion_screen build/fusion
	python3 -c 'import subprocess; subprocess.run(["build/fusion_test"],input=b"",stdout=subprocess.PIPE,check=True,timeout=10)'
synthesis-prove: build/fusion_test build/fusion_screen build/fusion
	python3 -m fusion.controls
synthesis-run: build/fusion
	python3 -m fusion.run
