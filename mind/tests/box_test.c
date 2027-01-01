#define _GNU_SOURCE
#include "box.h"
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <sys/socket.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>

#define CHECK(expr) do { if (!(expr)) _exit(__LINE__); } while (0)
#define DENIED(...) do { errno = 0; CHECK(syscall(__VA_ARGS__) == -1 && errno == EPERM); } while (0)

static void exercise(int input, int output)
{
    int file = open("/dev/null", O_RDWR);
    char byte = 0;
    pid_t parent = getppid();
    CHECK(file > 2);
    CHECK(dup2(input, 0) == 0 && dup2(output, 1) == 1);
    CHECK(box_enter() == 0);
    DENIED(SYS_read, file, &byte, 1);
    DENIED(SYS_write, file, &byte, 1);
    DENIED(SYS_write, 2, &byte, 1);
    DENIED(SYS_read, 1, &byte, 1);
    DENIED(SYS_write, 0, &byte, 1);
    DENIED(SYS_read, 1UL << 32, &byte, 1);
    DENIED(SYS_close, 1);
    DENIED(SYS_dup, 1);
    DENIED(SYS_openat, AT_FDCWD, "/dev/null", O_RDONLY, 0);
    DENIED(SYS_socket, AF_INET, SOCK_STREAM, 0);
    DENIED(SYS_fork);
    DENIED(SYS_execve, "/nonexistent", NULL, NULL);
    DENIED(SYS_ptrace, -1, parent, NULL, NULL);
    DENIED(SYS_kill, parent, 0);
    DENIED(SYS_getpid);
    CHECK(read(0, &byte, 1) == 1 && byte == 'a');
    CHECK(write(1, "b", 1) == 1);
    _exit(0);
}

int main(void)
{
    int input[2], output[2], status;
    char byte;
    if (pipe(input) || pipe(output) || write(input[1], "a", 1) != 1)
        return 1;
    close(input[1]);
    pid_t pid = fork();
    if (pid < 0)
        return 1;
    if (pid == 0)
        exercise(input[0], output[1]);
    close(output[1]);
    if (waitpid(pid, &status, 0) != pid || !WIFEXITED(status))
        return 1;
    if (WEXITSTATUS(status)) {
        fprintf(stderr, "Isolation check failed on line %d\n", WEXITSTATUS(status));
        return 1;
    }
    if (read(output[0], &byte, 1) != 1 || byte != 'b')
        return 1;
    /* Redirecting stdout to a file must make entry fail before filtering. */
    int fd = open("/dev/null", O_WRONLY);
    if (fd < 0 || dup2(input[0], 0) < 0 || dup2(fd, 1) < 0)
        return 1;
    CHECK(box_enter() == -1 && errno == EINVAL);
    _exit(0);
}
