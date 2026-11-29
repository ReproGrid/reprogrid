#include <algorithm>
#include <array>
#include <cmath>

using State = std::array<double, 4>;

struct Circuit {
    double vin, fp, rp, rs, lp, ls, mut, vf, rd, cap, lf, rf;
};

static State add(const State& value, const State& derivative, double step) {
    State out{};
    for (int k = 0; k < 4; ++k) {
        out[k] = value[k] + step * derivative[k];
    }
    return out;
}

static int conducting_mode(const Circuit& p, const State& x, double drive) {
    if (std::abs(x[1]) > 1e-10) return (x[1] > 0) ? 1 : -1;
    const double induced = p.mut*(drive*p.vin-p.rp*x[0])/p.lp;
    const double threshold = std::max(0.0, x[2] + 2*p.vf);
    if (std::abs(induced) <= threshold) return 0;
    return (induced > 0) ? 1 : -1;
}

static State dynamics(const Circuit& p, const State& x, double drive, int mode) {
    const double ip = x[0];
    const double is = x[1];
    const double voltage = std::max(x[2], -2.0*p.vf);
    const double field = x[3];
    const double primary = drive*p.vin-p.rp*ip;
    const double induced = p.mut*primary/p.lp;
    const double threshold = voltage+2.0*p.vf;
    const double leakage = p.ls-p.mut*p.mut/p.lp;
    const double secondary_rate = (mode == 0) ? 0.0 :
        (induced-mode*threshold-(p.rs+2*p.rd)*is)/leakage;
    const double cap_current = mode*is-field;
    const double cap_rate = (voltage <= -2*p.vf && cap_current < 0) ? 0.0 : cap_current/p.cap;
    return {(primary+p.mut*secondary_rate)/p.lp, secondary_rate,
            cap_rate, (voltage-p.rf*field)/p.lf};
}

static State smooth_step(const Circuit& p, const State& x, double h, double drive, int mode) {
    const State a = dynamics(p,x,drive,mode);
    const State b = dynamics(p,add(x,a,h/2),drive,mode);
    const State c = dynamics(p,add(x,b,h/2),drive,mode);
    const State d = dynamics(p,add(x,c,h),drive,mode);
    State result{};
    for (int k = 0; k < 4; ++k) {
        result[k] = x[k] + h*(a[k]+2*b[k]+2*c[k]+d[k])/6;
    }
    result[2] = std::max(result[2], -2.0*p.vf);
    return result;
}

static void advance(const Circuit& p, State& x, double h, double drive) {
    const int mode = conducting_mode(p,x,drive);
    if (mode == 0) x[1] = 0.0;
    State trial = smooth_step(p,x,h,drive,mode);
    if (mode != 0 && mode*trial[1] < 0 && mode*x[1] >= 0) {
        double left=0.0, right=h;
        for (int k = 0; k < 8; ++k) {
            const double mid=(left+right)/2;
            if (mode*smooth_step(p,x,mid,drive,mode)[1] >= 0) left=mid;
            else right=mid;
        }
        const double crossing=(left+right)/2;
        x=smooth_step(p,x,crossing,drive,mode);
        x[1]=0.0;
        const int after=conducting_mode(p,x,drive);
        trial=smooth_step(p,x,h-crossing,drive,after);
        if (after*trial[1] < 0) trial[1]=0.0;
    }
    x=trial;
}

static double magnetic_energy(const Circuit& p, const State& x) {
    return 0.5*p.lp*x[0]*x[0] + 0.5*p.ls*x[1]*x[1] - p.mut*x[0]*x[1]
        + 0.5*p.cap*x[2]*x[2] + 0.5*p.lf*x[3]*x[3];
}

extern "C" void evaluate(const double* params, double duty, int points,
                         int settle, int measured, double* output) {
    Circuit p{params[0], params[1], params[2], params[3], params[4], params[5],
              params[6], params[7], params[8], params[9], params[10], params[11]};
    const double period = 1.0/p.fp;
    const double hmax = period/points;
    const std::array<double, 5> widths{(1-duty)*period/4.0, duty*period/2.0,
        (1-duty)*period/2.0, duty*period/2.0, (1-duty)*period/4.0};
    const std::array<double, 5> gates{0., 1., 0., -1., 0.};
    State x{};
    for (int j = 0; j < 8; ++j) output[j] = 0.0;
    double initial_energy = 0.0;
    for (int cycle = 0; cycle < settle + measured; ++cycle) {
        if (cycle == settle) initial_energy = magnetic_energy(p, x);
        for (int block = 0; block < 5; ++block) {
            if (widths[block] <= 0.) continue;
            const int count = std::max(1, static_cast<int>(std::ceil(widths[block]/hmax)));
            const double h = widths[block]/count;
            const double u = gates[block];
            for (int n = 0; n < count; ++n) {
                const State old = x;
                advance(p, x, h, u);
                if (cycle < settle) continue;
                State mid{};
                for (int k = 0; k < 4; ++k) mid[k] = (old[k]+x[k])/2;
                const double is_abs = std::abs(mid[1]);
                const double balance = p.rp*mid[0]*mid[0] + (p.rs+2*p.rd)*mid[1]*mid[1]
                    + p.rf*mid[3]*mid[3] + 2*p.vf*is_abs;
                output[0] += h*mid[3];
                output[1] += h*u*mid[0];
                output[2] += h*mid[2];
                output[3] = std::max(output[3], x[2]);
                output[4] += h*balance;
                output[5] += h*is_abs;
                output[6] += h*mid[3]*mid[3];
            }
        }
    }
    const double window = measured*period;
    for (int j : {0, 1, 2, 4, 5, 6}) output[j] /= window;
    output[7] = p.vin*output[1] - output[4] - (magnetic_energy(p, x)-initial_energy)/window;
}
