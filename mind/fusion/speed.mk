include fusion/experiment.mk

build/fusion_rate: $(GEN) $(GEN_HDR) fusion/worker.c tests/fusion_rate.c | build
	$(CC) $(GEN_FLAGS) $(filter-out trust/twin.c,$(GEN)) tests/fusion_rate.c -lm -o $@
