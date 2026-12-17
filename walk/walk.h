#ifndef WALK_H
#define WALK_H

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum { workers = 6, steps = 12, bins = 2 * steps + 1, trials = 500000 };
typedef struct { int hist[bins]; } Hist;

/* Fixed xorshift32 streams make the serial and forked runs comparable. */
static uint32_t next_draw(uint32_t *state) {
    uint32_t x = *state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return *state = x;
}

static void simulate(Hist *row, int worker) {
    uint32_t state = 0x9e3779b9u * (worker + 1u);
    int count = trials / workers + (worker < trials % workers);

    for (int i = 0; i < count; i++) {
        int counter = 0;
        for (int j = 0; j < steps; j++) {
            int randnum = next_draw(&state) % 101;
            if (randnum >= 49)
                counter++;
            else
                counter--;
        }
        row->hist[counter + steps]++;
    }
}

static int printHistogram(const Hist *rows) {
    int total = 0;
    puts("position,count");
    for (int i = 0; i < bins; i++) {
        int count = 0;
        for (int w = 0; w < workers; w++)
            count += rows[w].hist[i];
        total += count;
        printf("%d,%d\n", i - steps, count);
    }
    return total == trials ? EXIT_SUCCESS : EXIT_FAILURE;
}
#endif
