/* pid.c */
typedef struct {
    float kp, ki, kd, dt, lo, hi, tf, b;
    float i, d, old;
} Pid;

void pid_start(Pid *c, float r, float y, float u) {
    c->i = u - c->kp * (c->b * r - y);
    c->d = 0;
    c->old = y;
}

float pid_step(Pid *c, float r, float y) {
    c->d = (c->tf * c->d - c->kd * (y - c->old))
           / (c->tf + c->dt);
    c->old = y;
    float p = c->kp * (c->b * r - y);
    float i = c->i + c->ki * (r - y) * c->dt;
    float want = p + i + c->d;
    float u = want;
    if (u < c->lo) u = c->lo;
    if (u > c->hi) u = c->hi;
    if (u == want || (want - u) * (i - c->i) < 0)
        c->i = i;
    return u;
}
