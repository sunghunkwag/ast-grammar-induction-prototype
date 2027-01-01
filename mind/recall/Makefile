include writegate/Makefile
build/recall: $(GEN) $(GEN_HDR) fusion/worker.c recall/observer.c | build
	$(CC) $(GEN_FLAGS) $(filter-out trust/twin.c,$(GEN)) recall/observer.c -lm -o $@
.PHONY: recall-screen
recall-screen: build/recall build/fusion
	OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m recall.screen
