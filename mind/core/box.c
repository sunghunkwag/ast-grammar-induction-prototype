#define _GNU_SOURCE
#include "box.h"
#include <errno.h>

#if defined(__linux__) && defined(__x86_64__) && !defined(__ILP32__)

#include <fcntl.h>
#include <linux/audit.h>
#include <linux/filter.h>
#include <linux/magic.h>
#include <linux/seccomp.h>
#include <stddef.h>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/vfs.h>
#include <unistd.h>

/* A descriptor number alone says nothing about its backing object. */
static int check_pipe(int fd, int mode, struct stat *info)
{
    struct statfs fs;
    int flags = fcntl(fd, F_GETFL);
    if (flags < 0 || fstat(fd, info) < 0 || fstatfs(fd, &fs) < 0)
        return -1;
    if ((flags & O_ACCMODE) != mode || !S_ISFIFO(info->st_mode) ||
        fs.f_type != PIPEFS_MAGIC) {
        errno = EINVAL;
        return -1;
    }
    return 0;
}

static int cap(int resource, rlim_t limit)
{
    struct rlimit bounds;
    if (getrlimit(resource, &bounds) < 0)
        return -1;
    if (bounds.rlim_cur > limit)
        bounds.rlim_cur = limit;
    if (bounds.rlim_max > limit)
        bounds.rlim_max = limit;
    return setrlimit(resource, &bounds);
}

#define LOAD(offset) BPF_STMT(BPF_LD | BPF_W | BPF_ABS, (offset))
#define EQ(value, yes, no) BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, (value), (yes), (no))
#define ALLOW BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW)
#define DENY BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ERRNO | EPERM)
#define ALLOW_CALL(number) EQ(number, 0, 1), ALLOW
/* On a syscall mismatch jump over the entire descriptor check. x86_64
 * is little endian. Reject nonzero bits above the low descriptor word. */
#define ALLOW_IO(number, fd)                                \
    EQ(number, 0, 6),                                       \
    LOAD(offsetof(struct seccomp_data, args[0]) + 4),       \
    EQ(0, 0, 3),                                            \
    LOAD(offsetof(struct seccomp_data, args[0])),           \
    EQ(fd, 0, 1),                                           \
    ALLOW, DENY

int box_enter(void)
{
    struct stat in, out;
    struct sock_filter rules[] = {
        LOAD(offsetof(struct seccomp_data, arch)),
        EQ(AUDIT_ARCH_X86_64, 1, 0), DENY,
        LOAD(offsetof(struct seccomp_data, nr)),
        ALLOW_CALL(SYS_exit),
        ALLOW_CALL(SYS_exit_group),
        ALLOW_CALL(SYS_rt_sigreturn),
        ALLOW_IO(SYS_read, STDIN_FILENO),
        ALLOW_IO(SYS_write, STDOUT_FILENO),
        DENY
    };
    struct sock_fprog program = {
        .len = sizeof rules / sizeof rules[0],
        .filter = rules
    };
    if (check_pipe(STDIN_FILENO, O_RDONLY, &in) < 0 ||
        check_pipe(STDOUT_FILENO, O_WRONLY, &out) < 0)
        return -1;
    if (in.st_dev == out.st_dev && in.st_ino == out.st_ino) {
        errno = EINVAL;
        return -1;
    }
    if (prctl(PR_SET_NO_NEW_PRIVS, 1L, 0L, 0L, 0L) < 0 ||
        prctl(PR_SET_DUMPABLE, 0L, 0L, 0L, 0L) < 0 ||
        cap(RLIMIT_CORE, 0) < 0 || cap(RLIMIT_AS, 256UL * 1024 * 1024) < 0 ||
        cap(RLIMIT_CPU, 300) < 0 ||
        syscall(SYS_close_range, 2U, ~0U, 0U) < 0)
        return -1;
    /* TSYNC may return a positive failing thread ID. Only zero is success. */
    return syscall(SYS_seccomp, SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_TSYNC,
                   &program) == 0 ? 0 : -1;
}
#else
int box_enter(void)
{
    errno = ENOTSUP;
    return -1;
}
#endif
