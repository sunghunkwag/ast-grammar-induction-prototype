include interaction/Makefile
build/writegate_base.h: fusion/worker.c writegate/Makefile | build
	sed -e 's/^static State s;$$/static State paths[25];\n#define s paths[path_id]/' \
	    -e 's/^static Output o;$$/static Output outputs[25];\n#define o outputs[path_id]/' $< > $@
build/writegate: build/writegate_base.h $(GEN) $(GEN_HDR) writegate/observer.c writegate/memory.c
	$(CC) $(GEN_FLAGS) $(filter-out trust/twin.c core/mind.c,$(GEN)) writegate/observer.c writegate/memory.c -lm -o $@
.PHONY: writegate-screen
writegate-screen: build/writegate build/fusion
	OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -m writegate.screen
