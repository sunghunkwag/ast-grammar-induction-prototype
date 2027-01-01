include coupled/Makefile
build/coupled_rate: $(GEN) $(GEN_HDR) fusion/worker.c coupled/net.h coupled/net.c coupled/worker.c tests/coupled_rate.c | build
	sed '/^int main(void)/,$$d' coupled/worker.c > build/coupled_kernel.h
	$(CC) $(PAIR_FLAGS) $(filter-out trust/twin.c,$(GEN)) coupled/net.c tests/coupled_rate.c -lm -o $@
