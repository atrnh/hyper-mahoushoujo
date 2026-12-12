#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <random>
using namespace std;
constexpr int W = 1920, H = 1200, A = 1776, B = 1110, X = 34, Y = 65;
constexpr float px = A / 1586.f;
float sq(float x) { return x * x; }
float saturate(float x) { return clamp(x, 0.f, 1.f); }
float smoothstep(float a, float b, float x) {
    x = saturate((x - a) / (b - a));
    return x * x * (3 - 2 * x);
}
float gaussian(float x) { return abs(x) >= 3.4f ? 0.f : expf(-x * x); }
float mix(float a, float b, float t) { return a + (b - a) * t; }
// Coordinates for lights and particles are relative to the 1586 x 992 source.
float tex[B][A], frame[H][W];
struct Light {
    float wing, arrival, rim, pond, light;
};
Light field[B][A];
void prepare() {
    for (int j = 0; j < B; j++)
        for (int i = 0; i < A; i++) {
            float x = i / px, y = j / px;
            int r = getchar(), g = getchar(), b = getchar();
            if (b == EOF) {
                fputs("Incomplete source image\n", stderr);
                exit(1);
            }
            float l = r * .24f + g * .53f + b * .23f;
            tex[j][i] = max(0.f, l - 9.f) * 1.04f * smoothstep(1586, 1540, x) * smoothstep(990, 920, y);
            float dx = x - 1134, dy = y - 519;
            float d = hypotf(dx, dy);
            // Follow the bun, hair and collar to keep the wings behind the figure.
            float border = (y < 360   ? 1015 + 0.37f * (y - 350)
                            : y < 408 ? 1052 + sqrtf(max(0.f, 715 - sq(y - 389)))
                            : y < 514 ? 1071 + .54f * (y - 408)
                            : y < 570 ? 1128 + .76f * (y - 514)
                                      : 1172 + .48f * (y - 570));
            float wing = max(smoothstep(366, 335, y), smoothstep(border - 4, border + 4, x)) *
                         smoothstep(656, 590, y);
            float angle = atan2f(dy, dx);
            float delay =
                0.13f * sinf(angle * 4.5f + 0.003f * d) + 0.045f * sinf(angle * 21 + 0.01f * d);
            float arrival = 1.85f + powf(d / 620, 1.4f) * 1.32f + delay * saturate(d / 120);
            field[j][i] = {wing, arrival, 1.06f + hypotf(x - 814, y - 837) * .00165f,
                           hypotf(x - 814, (y - 837) * 7.1f), gaussian(d / 96)};
        }
}
// Scale-space halo and diffraction spikes for a point of light.
void glint(float x, float y, float radius, float amp, float spike = 0, float stretch = 1) {
    if (amp <= .2f)
        return;
    x = x * px + X;
    y = y * px + Y;
    float w = px * radius, h = w * stretch;
    float u = max(5 * w, spike * px), v = max(5 * h, 1.4f * spike * px);
    for (int j = max(0, int(y - v)); j <= min(H - 1, int(y + v)); j++)
        for (int i = max(0, int(x - u)); i <= min(W - 1, int(x + u)); i++) {
            float a = abs(i - x), b = abs(j - y), d = sq(a / w) + sq(b / h);
            float light = expf(-d) + .21f * expf(-d * .18f) + .042f * expf(-d * .05f);
            if (spike > 0) {
                float rays =
                    sq(saturate(1 - a / u)) * gaussian(b / (.58f + w * .19f * saturate(1 - a / u))) +
                    sq(saturate(1 - b / v)) * gaussian(a / (.58f + w * .19f * saturate(1 - b / v)));
                light += .94f * rays;
            }
            frame[j][i] += amp * light;
        }
}
void effects(float t) {
    // A point of light falls into the pool, followed by a crown of droplets.
    mt19937 gen(249);
    auto rnd = [&]() { return gen() / 4294967296.f; };
    constexpr float hit = 1.06;
    float age = t - hit;
    auto path = [](float u) { return 814 - 96 * sq(1 - u) + 30 * sin(5 * u) * (1 - u); };
    auto height = [](float u) { return 409 + 428 * sq(u); };
    // Ease in slowly because the core, rays and trail add up before highlight compression.
    auto sparkFade = [](float u) { return sq(smoothstep(0, .68f, u * hit)); };
    float a = t / hit;
    if (a <= 1) {
        float m = sparkFade(a);
        float x = path(a), y = height(a);
        glint(x, y, 4.7, m * 196, 20 + 8 * gaussian((a - .29f) * 13), 1 + sq(a));
        glint(x, y, 19, m * 24);
        glint(x, 1674 - y, 6, m * 154 * gaussian((y - 837) / 92), 0, 2.4);
    }
    for (int i = 0; i < 95; i++) {
        float q = i / 95.f, u = a - .19f * q;
        if (u < 0 || u > 1)
            continue;
        glint(path(u), height(u), 1.9f - q, 16 * sq(1 - q) * sparkFade(u));
    }
    for (int k = 0; k < 62; k++) {
        float p = rnd(), s = a - p, dx = rnd() - .5f, dy = rnd(), r = rnd();
        if (s < 0)
            continue;
        glint(path(p) + dx * s * 105, height(p) + s * dy * 50, .65f + r,
              (60 + 100 * r) * sparkFade(p) * smoothstep(.34, 0, s));
    }
    glint(814, 837, 7, 174 * gaussian(age / .09f), 44, .65);
    glint(814, 837, 46, 54 * gaussian(age / .19f), 0, .22);
    for (int i = 0; i < 65; i++) {
        float v = rnd(), s = age - .06f * rnd(), angle = 6.283f * rnd(), r = .55f + 1.24f * rnd();
        float f = s / (.23f + .56f * v);
        if (f < 0 || f >= 1)
            continue;
        float dist = (50 + 90 * v) * f;
        float x = 814 + cosf(angle) * dist, y = 837 + sinf(angle) * dist * .125f;
        float h = 4 * f * (1 - f) * (6 + 68 * v * v);
        float m = 125 * smoothstep(1, .6, f);
        glint(x, y - h, r, m, 0, 1.55);
        glint(x, y + h, r, m * .4f, 0, 1.95);
    }
    // Wing dust is emitted in depth, with drag and slow gravity.
    for (int i = 0; i < 590; i++) {
        float p = rnd(), v = rnd(), r = rnd(), b = rnd(), z = 2 * rnd() - 1;
        float dir = p < .32f ? -1.85f + .46f * z : p < .80f ? -.69f + .40f * z : -.055f + .42f * z;
        float age = t - 1.88f - .62f * sq(v) - .22f * b;
        float ttl = 1.05f + .97f * r, u = age / ttl;
        if (u <= 0 || u >= 1)
            continue;
        float depth = 1 + .35f * (b - .5f) * u;
        float len = (135 + 395 * v) * (1 - expf(-3.2f * u)) * depth;
        float turbulence = 25 * sinf(6 * u + p * 20) * u;
        float x = 1130 + len * cosf(dir) + turbulence + 55 * u;
        float y = 512 + len * sinf(dir) + u * u * (80 - 147 * b);
        float visible = max(smoothstep(1120, 1158, x), smoothstep(384, 333, y));
        float twinkle = gaussian((u - .42f - .3f * z) / .071f);
        float m = visible * (47 + 116 * b + 100 * twinkle) * smoothstep(0, .21, u) *
                  smoothstep(1, .54, u) * smoothstep(4.32, 3.8, t) * smoothstep(1580, 1490, x) *
                  smoothstep(6, 75, y);
        float size = (.64f + 2.3f * sq(r)) * depth;
        glint(x, y, size, m, i % 17 == 0 ? twinkle * 18 : 0);
        if (u < .53f) {
            float trace = 12 * (1 - u / .53f);
            for (int j = 1; j <= 8; j++)
                glint(x - trace * j / 8 * cosf(dir), y - trace * j / 8 * sinf(dir), size * .78f,
                      m * (9 - j) * .017f);
        }
    }
    // Pinpoint glints on individual paint flecks, the crown and the waterline.
    constexpr float stars[][4] = {{968, 392, 1.788, 18}, {1129, 514, 2.01, 46}, {1056, 377, 2.22, 22},
                                  {1182, 521, 2.38, 26}, {1401, 343, 2.75, 25}, {1114, 309, 2.67, 15},
                                  {1298, 210, 3.14, 29}, {1170, 674, 2.65, 14}, {1023, 165, 3.25, 19},
                                  {1380, 83, 3.52, 17},  {1496, 445, 3.71, 22}, {889, 627, 2.16, 12},
                                  {819, 800, 1.39, 23},  {1317, 781, 2.4, 21},  {1290, 853, 3.27, 12},
                                  {1238, 485, 3.91, 12}, {970, 407, 3.51, 12}};
    for (auto &pt : stars) {
        float m = gaussian((t - pt[2]) / .126f);
        glint(pt[0], pt[1], 2.5f * m + .75f, 173 * m, pt[3] * sqrtf(m));
    }
}
void draw(float t) {
    float age = t - 1.06f, flash = gaussian((t - 2.04f) / .24f);
    for (int j = 0; j < B; j++)
        for (int i = 0; i < A; i++) {
            float x = i / px, y = j / px;
            auto f = field[j][i];
            float dt = t - f.arrival;
            float pop = gaussian((dt - .12f) / .21f);
            float light =
                smoothstep(-.08, .23, dt) * (1 + pop * .48f + .15f * gaussian((dt - .43f) / .34f));
            float rim = .1f + .28f * smoothstep(.02f, .95f, t) +
                        .62f * smoothstep(-.11, .37, t - f.rim) +
                        .33f * gaussian((t - f.rim - .13f) / .155f);
            float bright = mix(rim, light, f.wing);
            float val = tex[j][i] * bright;
            val += f.light * flash * (45 + tex[j][i] * .18f);
            if (y > 755 && age > 0 && age < 3.15f) {
                float len = f.pond;
                float wave = 0;
                for (int k = 0; k < 3; k++) {
                    float u = age - k * .21f;
                    if (u <= 0)
                        continue;
                    float radius = 356 * log1pf(u * 1.72f);
                    float diff = len - radius;
                    wave += (gaussian(diff / (5 + u * 2.5f)) + .095f * gaussian(diff / 24)) *
                            smoothstep(2.37, .06, u) * (1 - .22f * k);
                }
                float ring = wave * (.63f + .37f * cosf(.047f * x + .092f * y + 3 * age)) *
                             smoothstep(773, 810, y);
                val += ring * 182 * (1 - smoothstep(880, 952, x) * smoothstep(818, 805, y));
                // Interference patterns break up the pool's reflected light.
                float q = age - len * .0019f;
                float mask =
                    smoothstep(806, 862, y) * smoothstep(-.04f, .25f, q) * smoothstep(3.05, 1.0, age);
                val *= 1 + mask * (.47f * sinf(y * .34f - q * 13 + 1.3f * sinf(.047f * x)) +
                                   .24f * cosf(.89f * y - 7 * q) + .63f * wave);
            }
            frame[j + Y][i + X] = val;
        }
    effects(t);
}

// Interpolate the theme's sRGB colors at the specified brightness stops.
using RGB = array<unsigned char, 3>;
array<RGB, 256> palette(int argc, char **argv) {
    array<RGB, 256> ramp{};
    int last = 0;
    RGB previous{};
    for (int i = 1; i < argc; i += 2) {
        int v = atoi(argv[i]);
        if (v < last || v > 255)
            exit(1);
        unsigned color = strtoul(argv[i + 1], nullptr, 16);
        for (int j = last; j <= v; j++) {
            float t = v == last ? 1 : float(j - last) / (v - last);
            for (int k = 0; k < 3; k++) {
                int target = (color >> (16 - k * 8)) & 255;
                ramp[j][k] = round(mix(previous[k], target, t));
            }
        }
        last = v;
        previous = ramp[v];
    }
    if (last != 255)
        exit(1);
    return ramp;
}

int main(int argc, char **argv) {
    if (argc < 6 || argc % 2 != 0)
        return 1;
    FILE *still = fopen(argv[1], "wb");
    if (!still)
        return 1;
    auto colors = palette(argc - 1, argv + 1);
    prepare();
    static RGB pixels[H][W];
    for (int k = 0; k < 138; k++) {
        draw(k / 30.f);
        for (int j = 0; j < H; j++)
            for (int i = 0; i < W; i++) {
                float v = frame[j][i];
                // Roll off the highlights so the flare retains its brush texture.
                if (v > 200)
                    v = 200 + 55 * (1 - expf(-(v - 200) / 55));
                pixels[j][i] = colors[clamp(int(v + .5f), 0, 255)];
            }
        if (fwrite(pixels, 1, sizeof pixels, stdout) != sizeof pixels)
            return 1;
        if (k == 137 && fwrite(pixels, 1, sizeof pixels, still) != sizeof pixels)
            return 1;
    }
    return fclose(still) != 0 || fflush(stdout) != 0;
}
