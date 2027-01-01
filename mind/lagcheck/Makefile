include coupled/Makefile
build/lagcheck: $(GEN) $(GEN_HDR) fusion/worker.c coupled/net.h coupled/net.c coupled/worker.c lagcheck/observer.c | build
	sed '/^int main(void)/,$$d' coupled/worker.c > build/lagcheck_kernel.h
	$(CC) $(PAIR_FLAGS) $(filter-out trust/twin.c,$(GEN)) coupled/net.c lagcheck/observer.c -lm -o $@
.PHONY: lagcheck-screen
lagcheck-screen: build/lagcheck build/coupled
	OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m lagcheck.screen
