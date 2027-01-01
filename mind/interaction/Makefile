include fusion/experiment.mk
build/interaction_observer: $(GEN) $(GEN_HDR) fusion/worker.c interaction/observer.c | build
	$(CC) $(GEN_FLAGS) $(filter-out trust/twin.c,$(GEN)) interaction/observer.c -lm -o $@
.PHONY: interaction-screen
interaction-screen: build/interaction_observer build/fusion
	OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -m interaction.screen
