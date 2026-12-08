// SPDX-License-Identifier: AGPL-3.0-or-later
/* Minimal newlib hooks: stdout is the initialized debug UART, stdin is absent. */

#include <errno.h>
#include <limits.h>
#include <stddef.h>
#include <stdint.h>
#include <sys/stat.h>
#include <sys/types.h>

#include "dbg_uart.h"

extern char _end;
extern char _estack;
extern char _Min_Stack_Size;

static uintptr_t heap_break;

void *_sbrk(ptrdiff_t increment)
{
    if (!heap_break) {
        heap_break = (uintptr_t)&_end;
    }

    uintptr_t limit = (uintptr_t)&_estack - (uintptr_t)&_Min_Stack_Size;
    uintptr_t current = heap_break;
    uintptr_t heap_start = (uintptr_t)&_end;
    if (current > limit) {
        errno = ENOMEM;
        return (void *)-1;
    }

    if (increment >= 0) {
        uintptr_t amount = (uintptr_t)increment;
        if (amount > limit - current) {
            errno = ENOMEM;
            return (void *)-1;
        }
        heap_break += amount;
    } else {
        uintptr_t amount = (uintptr_t)(-(increment + 1)) + 1u;
        if (amount > current - heap_start) {
            errno = ENOMEM;
            return (void *)-1;
        }
        heap_break -= amount;
    }
    return (void *)current;
}

int _write(int fd, const char *data, int length)
{
    if ((fd != 1 && fd != 2) || !data || length < 0) {
        errno = EBADF;
        return -1;
    }
    int written = dbg_uart_write((const uint8_t *)data, (size_t)length);
    if (written < 0) {
        errno = EIO;
    }
    return written;
}

int _read(int fd, char *data, int length)
{
    (void)data;
    (void)length;
    errno = fd == 0 ? EAGAIN : EBADF;
    return -1;
}

int _close(int fd)
{
    if (fd >= 0 && fd <= 2) {
        return 0;
    }
    errno = EBADF;
    return -1;
}

int _fstat(int fd, struct stat *status)
{
    if (fd < 0 || fd > 2 || !status) {
        errno = EBADF;
        return -1;
    }
    status->st_mode = S_IFCHR;
    return 0;
}

int _isatty(int fd)
{
    return fd >= 0 && fd <= 2;
}

off_t _lseek(int fd, off_t offset, int origin)
{
    (void)offset;
    (void)origin;
    errno = fd >= 0 && fd <= 2 ? ESPIPE : EBADF;
    return (off_t)-1;
}

int _getpid(void)
{
    return 1;
}

int _kill(int pid, int signal)
{
    (void)pid;
    (void)signal;
    errno = EINVAL;
    return -1;
}

void _exit(int status)
{
    (void)status;
    __asm volatile("cpsid i");
    for (;;) {
        __asm volatile("wfi");
    }
}
