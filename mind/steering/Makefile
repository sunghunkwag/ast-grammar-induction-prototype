# From mind/ run make -f steering/Makefile steering-test
include Makefile
POLICY = steering/steer.c steering/search.c
STEER_HEADERS = $(HEADERS) steering/steer.h steering/replay.h
.PHONY: steering-build steering-test steering-run
build/steering: $(BASE) $(POLICY) steering/worker.c steering/replay.c $(STEER_HEADERS) | build
	$(CC) $(CFLAGS) $(BASE) $(POLICY) steering/worker.c steering/replay.c -lm -o $@
build/steering_invariants: $(BASE) $(POLICY) steering/invariants.c $(STEER_HEADERS) | build
	$(CC) $(CFLAGS) $(BASE) $(POLICY) steering/invariants.c -lm -o $@
build/steering_replay_test: $(BASE) steering/replay.c steering/replay_test.c $(STEER_HEADERS) | build
	$(CC) $(CFLAGS) $(BASE) steering/replay.c steering/replay_test.c -o $@
steering-build: build/learner build/box_test build/steering
steering-test: steering-build build/steering_invariants build/steering_replay_test
	build/box_test
	python3 -c 'import subprocess as sp; [sp.run(["build/steering_"+s],input=b"",stdout=sp.PIPE,check=True,timeout=20) for s in ("invariants","replay_test")]'
	python3 -m unittest -v steering.test_report steering.test_panel steering.test_client
steering-run: steering-test
	OPENBLAS_NUM_THREADS=1 python3 -m steering.run --jobs 2
