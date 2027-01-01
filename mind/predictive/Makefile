include coupled/Makefile
build/predictive: $(GEN) $(GEN_HDR) fusion/worker.c coupled/net.h coupled/net.c coupled/worker.c predictive/observer.c | build
	sed '/^int main(void)/,$$d' coupled/worker.c > build/predictive_kernel.h
	$(CC) $(PAIR_FLAGS) $(filter-out trust/twin.c,$(GEN)) coupled/net.c predictive/observer.c -lm -o $@
.PHONY: predictive-screen
predictive-screen: build/predictive build/coupled build/predictive_layout
	OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -m predictive.screen
build/predictive_layout: $(GEN_HDR) predictive/layout.c | build
	$(CC) $(PAIR_FLAGS) predictive/layout.c -o $@
