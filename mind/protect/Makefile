include fusion/experiment.mk
build/protect: build/birth-files $(GEN) $(GEN_HDR) protect/observer.c
	$(CC) $(CFLAGS) -Ibuild/birth -Itrust -Ifusion build/birth/mind.c core/box.c build/birth/router.c trust/gate.c trust/twin.c fusion/generate.c protect/observer.c -lm -o $@
