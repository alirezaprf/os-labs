#include <errno.h>
#include <sys/ipc.h>
#include <sys/shm.h>
#include <sys/wait.h>
#include <unistd.h>

#include "walk.h"

int main(void) {
    int id = shmget(IPC_PRIVATE, workers * sizeof(Hist), IPC_CREAT | 0600);
    if (id < 0) {
        perror("shmget");
        return EXIT_FAILURE;
    }
    Hist *rows = shmat(id, NULL, 0);
    if (rows == (void *)-1) {
        perror("shmat");
        shmctl(id, IPC_RMID, NULL);
        return EXIT_FAILURE;
    }
    /* Children inherit the attachment. The last detach frees the segment. */
    if (shmctl(id, IPC_RMID, NULL) < 0) {
        perror("shmctl");
        shmdt(rows);
        return EXIT_FAILURE;
    }

    pid_t children[workers];
    int started = 0;
    for (int w = 0; w < workers; w++) {
        pid_t pid = fork();
        if (pid < 0) {
            perror("fork");
            break;
        }
        if (pid == 0) {
            simulate(&rows[w], w);
            _exit(EXIT_SUCCESS);
        }
        children[started++] = pid;
    }

    int failed = started != workers;
    for (int w = 0; w < started; w++) {
        int status;
        pid_t result;
        do {
            result = waitpid(children[w], &status, 0);
        } while (result < 0 && errno == EINTR);
        if (result < 0 || !WIFEXITED(status) || WEXITSTATUS(status) != 0) {
            fprintf(stderr, "Worker %d failed\n", w);
            failed = 1;
        }
    }

    int rc = failed ? EXIT_FAILURE : printHistogram(rows);
    if (shmdt(rows) < 0) {
        perror("shmdt");
        return EXIT_FAILURE;
    }
    return rc;
}
