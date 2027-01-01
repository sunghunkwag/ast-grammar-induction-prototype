include coupled/Makefile

build/graft-observer: $(GEN) $(GEN_HDR) fusion/worker.c coupled/net.h coupled/net.c coupled/worker.c graft/observer.c graft/Makefile | build
	sed '/^int main(void)/,$$d' coupled/worker.c > build/graft_kernel.h
	$(CC) $(PAIR_FLAGS) $(filter-out trust/twin.c,$(GEN)) coupled/net.c graft/observer.c -lm -o $@
