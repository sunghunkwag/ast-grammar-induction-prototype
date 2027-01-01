include fusion/experiment.mk
build/intervene: $(GEN) $(GEN_HDR) fusion/worker.c fusion/intervene.c | build
	$(CC) $(GEN_FLAGS) $(filter-out trust/twin.c,$(GEN)) fusion/intervene.c -lm -o $@
