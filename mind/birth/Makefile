include Makefile
# Each mask owns only the active world. All previous worlds are inaccessible.
build/birth-files: core/mind.c core/mind.h hiring/router.c hiring/router.h | build
	mkdir -p build/birth
	cp core/mind.c hiring/router.c hiring/router.h build/birth/
	sed 's/WORLDS=48/WORLDS=1/' core/mind.h > build/birth/mind.h
	grep -q 'WORLDS=1,' build/birth/mind.h
	touch $@
build/birth_screen: build/birth-files birth/observer.c core/box.c core/box.h
	$(CC) $(CFLAGS) -Ibuild/birth core/box.c build/birth/mind.c build/birth/router.c birth/observer.c -lm -o $@
