include birth/Makefile
build/fusion_screen: build/birth-files fusion/observer.c core/box.c core/box.h
	$(CC) $(CFLAGS) -Ibuild/birth core/box.c build/birth/mind.c build/birth/router.c fusion/observer.c -lm -o $@
