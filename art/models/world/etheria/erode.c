// Rivers cut the land while the mountains rise: stream power erosion, solved from the mouth of each river upwards.
// Every cell drains, because the land is first filled from the sea inwards (priority flood).
#include <math.h>
#include <stdint.h>
#include <stdlib.h>

typedef struct { float h; int32_t i; } Node;

static void push(Node *heap, int *count, Node node) {
    int i = (*count)++;
    while (i && heap[(i - 1) / 2].h > node.h) { heap[i] = heap[(i - 1) / 2]; i = (i - 1) / 2; }
    heap[i] = node;
}

static Node pop(Node *heap, int *count) {
    Node top = heap[0], last = heap[--*count];
    int i = 0;
    for (;;) {
        int child = 2 * i + 1;
        if (child >= *count) break;
        if (child + 1 < *count && heap[child + 1].h < heap[child].h) child++;
        if (heap[child].h >= last.h) break;
        heap[i] = heap[child]; i = child;
    }
    heap[i] = last;
    return top;
}

// height, uplift: n*n; fixed: 1 where the height never changes (water, edge of the map). flow receives the drained area.
// head: area that slopes above the first stream already collect; the larger, the rounder the summits.
int erode(int n, int steps, float cell, float dt, float k, float talus, float creep, float head,
          float *height, const float *uplift, const uint8_t *fixed, float *flow, uint32_t seed) {
    int total = n * n;
    Node *heap = malloc(sizeof(Node) * total);
    int32_t *order = malloc(sizeof(int32_t) * total), *to = malloc(sizeof(int32_t) * total);
    float *filled = malloc(sizeof(float) * total), *step = malloc(sizeof(float) * total);
    uint8_t *seen = malloc(total);
    static const int dx[8] = {1, 0, -1, 0, 1, 1, -1, -1}, dy[8] = {0, 1, 0, -1, 1, -1, 1, -1};
    if (!heap || !order || !to || !filled || !step || !seen) return 1;
    for (int round = 0; round < steps; round++) {
        int waiting = 0, done = 0;
        for (int i = 0; i < total; i++) {
            seen[i] = fixed[i]; to[i] = i; step[i] = 1; filled[i] = height[i];
            if (fixed[i]) push(heap, &waiting, (Node){height[i], i});
        }
        while (waiting) {
            Node node = pop(heap, &waiting);
            int i = node.i, x = i % n, y = i / n;
            order[done++] = i;
            if (!fixed[i]) {                                   // steepest way down, with some chance so rivers do not run straight
                float best = 0;
                for (int d = 0; d < 8; d++) {
                    int a = x + dx[d], b = y + dy[d];
                    if (a < 0 || b < 0 || a >= n || b >= n) continue;
                    int j = b * n + a;
                    if (!seen[j] || filled[j] >= filled[i]) continue;
                    float length = d < 4 ? 1.f : 1.41421356f;
                    seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5;
                    float slope = (filled[i] - filled[j]) / length * (0.75f + 0.5f * (seed & 0xffff) / 65535.f);
                    if (slope > best) { best = slope; to[i] = j; step[i] = length; }
                }
            }
            for (int d = 0; d < 8; d++) {
                int a = x + dx[d], b = y + dy[d];
                if (a < 0 || b < 0 || a >= n || b >= n) continue;
                int j = b * n + a;
                if (seen[j]) continue;
                seen[j] = 1;
                filled[j] = height[j] > filled[i] ? height[j] : filled[i] + 1e-5f;
                to[j] = i; step[j] = d < 4 ? 1.f : 1.41421356f;
                push(heap, &waiting, (Node){filled[j], j});
            }
        }
        for (int i = 0; i < total; i++) flow[i] = cell * cell;
        for (int o = done - 1; o >= 0; o--) if (to[order[o]] != order[o]) flow[to[order[o]]] += flow[order[o]];
        for (int o = 0; o < done; o++) {
            int i = order[o], j = to[i];
            if (fixed[i] || i == j) continue;
            float length = step[i] * cell, f = k * dt * sqrtf(flow[i] + head) / length;
            float h = (filled[i] + dt * uplift[i] + f * height[j]) / (1 + f);
            float most = height[j] + talus * length;            // no slope steeper than loose rock allows
            height[i] = h > most ? most : h;
        }
        for (int i = 0; i < total; i++) filled[i] = height[i];
        for (int y = 1; y < n - 1; y++) for (int x = 1; x < n - 1; x++) {
            int i = y * n + x;
            if (!fixed[i]) height[i] += creep * (filled[i - 1] + filled[i + 1] + filled[i - n] + filled[i + n] - 4 * filled[i]);
        }
    }
    free(heap); free(order); free(to); free(filled); free(step); free(seen);
    return 0;
}
