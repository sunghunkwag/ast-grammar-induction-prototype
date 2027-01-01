include fusion/experiment.mk
PAIR_FLAGS = $(GEN_FLAGS) -Icoupled
build/coupled: $(GEN) $(GEN_HDR) fusion/worker.c coupled/net.h coupled/net.c coupled/worker.c | build
	$(CC) $(PAIR_FLAGS) $(filter-out trust/twin.c,$(GEN)) coupled/net.c coupled/worker.c -lm -o $@
build/coupled_test: $(GEN) $(GEN_HDR) coupled/net.h coupled/net.c tests/coupled_test.c | build
	$(CC) $(PAIR_FLAGS) $(GEN) coupled/net.c tests/coupled_test.c -lm -o $@
.PHONY: coupled-test coupled-run
coupled-test: synthesis-test build/coupled_test build/coupled
	build/coupled_test
coupled-run: build/coupled
	python3 -m coupled.run
