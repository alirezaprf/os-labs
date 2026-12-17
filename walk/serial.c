#include "walk.h"

int main(void) {
    Hist rows[workers] = {0};
    for (int w = 0; w < workers; w++)
        simulate(&rows[w], w);
    return printHistogram(rows);
}
