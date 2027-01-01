# Keep the previous native builds and protocol hashes intact.
include Makefile
build/lens_screen: $(TRUST) $(TRUST_HEADERS) lens/observer.c lens/observer_main.c | build
	$(CC) $(TRUST_FLAGS) $(TRUST) lens/observer.c lens/observer_main.c -lm -o $@
