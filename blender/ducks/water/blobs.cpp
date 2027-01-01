// Loose lumps of water in the air tear apart: every piece of the surface that hangs on nothing is taken out of the mesh and becomes spray.
// blobs infolder outfolder first last [size] [thin] [height]   g++ -O3 -march=native -fopenmp water/blobs.cpp -o blobs
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <array>
#include <cstdint>
#include <string>
#include <unordered_map>
#include <algorithm>
using namespace std;
static uint32_t mixh(uint32_t a) { a ^= a >> 16; a *= 0x7feb352du; a ^= a >> 15; a *= 0x846ca68bu; a ^= a >> 16; return a; }
int main(int ac, char** av) {
    string in = av[1], out = av[2]; int f0 = atoi(av[3]), f1 = atoi(av[4]); float big = ac > 5 ? atof(av[5]) : 14.f, thin = ac > 6 ? atof(av[6]) : .21f, high = ac > 7 ? atof(av[7]) : -2.4f;
#pragma omp parallel for schedule(dynamic, 1)
    for (int f = f0; f <= f1; f++) {
        char nm[32]; snprintf(nm, 32, "/w%04d.bin", f); FILE* g = fopen((in + nm).c_str(), "rb"); if (!g) continue; int hd[4]; if (fread(hd, 4, 4, g) != 4) { fclose(g); continue; } size_t nv = hd[0], nf = hd[1], nd = hd[2]; vector<float> V(nv * 3), A(nv * 6), D(nd * 10); vector<int> F(nf * 4); bool ok = fread(V.data(), 4, V.size(), g) == V.size() && fread(A.data(), 4, A.size(), g) == A.size() && fread(F.data(), 4, F.size(), g) == F.size() && fread(D.data(), 4, D.size(), g) == D.size(); fclose(g); if (!ok) { printf("%d is cut short\n", f); continue; }
        vector<int> p(nv); for (size_t i = 0; i < nv; i++) p[i] = i; auto find = [&](int a) { while (p[a] != a) { p[a] = p[p[a]]; a = p[a]; } return a; };
        // sheets in the air that are thinner than water can stay: torn open along their thin places (the picture fades them out before they tear: "open" in stormsea.py)
        auto ramp = [](float a, float b, float x) { float u = min(1.f, max(0.f, (x - a) / (b - a))); return u * u * (3 - 2 * u); }; float hi_ = high + 4.5f * ramp(74, 92, f), th_ = thin * (.25f + .75f * ramp(38, 50, f));                  // the falling crest stays whole until it bursts on the ship; later the sea itself stands that high
        vector<char> torn(nv, 0); for (size_t i = 0; i < nv; i++) { float* a = &A[6 * i]; if (V[3 * i + 2] < hi_) continue; float soft = min(1.f, (V[3 * i + 2] - hi_) / 2.f); torn[i] = a[1] < th_ * soft; } size_t m0 = 0; for (size_t q = 0; q < nf; q++) { int* w = &F[4 * q]; if (torn[w[0]] + torn[w[1]] + torn[w[2]] + torn[w[3]] > 1) continue; for (int k = 0; k < 4; k++) F[4 * m0 + k] = w[k]; m0++; } nf = m0;
        for (size_t q = 0; q < nf; q++) for (int k = 1; k < 4; k++) { int a = find(F[4 * q]), b = find(F[4 * q + k]); if (a != b) p[max(a, b)] = min(a, b); }
        struct C { float lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9}; size_t n = 0; double vol = 0; }; unordered_map<int, C> M; for (size_t i = 0; i < nv; i++) { C& c = M[find(i)]; c.n++; for (int k = 0; k < 3; k++) c.lo[k] = min(c.lo[k], V[3 * i + k]), c.hi[k] = max(c.hi[k], V[3 * i + k]); }
        for (size_t q = 0; q < nf; q++) { int* w = &F[4 * q]; for (int s = 0; s < 2; s++) { float *a = &V[3 * w[0]], *b = &V[3 * w[1 + s]], *c = &V[3 * w[2 + s]]; M[find(w[0])].vol += (a[0] * (b[1] * (double)c[2] - b[2] * (double)c[1]) + a[1] * (b[2] * (double)c[0] - b[0] * (double)c[2]) + a[2] * (b[0] * (double)c[1] - b[1] * (double)c[0])) / 6; } }
        int mainc = 0; size_t mx = 0; for (auto& m : M) if (m.second.n > mx) mx = m.second.n, mainc = m.first;
        vector<char> cut(nv, 0), wet(nv, 0); int lumps = 0, pockets = 0; double lost = 0; unordered_map<int, int> kind; for (auto& m : M) { C& c = m.second; float d = sqrtf(pow(c.hi[0] - c.lo[0], 2) + pow(c.hi[1] - c.lo[1], 2) + pow(c.hi[2] - c.lo[2], 2)); if (m.first == mainc || d > big) { kind[m.first] = 0; continue; } bool water = c.vol > 0; kind[m.first] = water ? 2 : 1; water ? lumps++ : pockets++; if (water) lost += c.vol; }
        for (size_t i = 0; i < nv; i++) { int k = kind[find(i)]; cut[i] = k > 0; wet[i] = k == 2 || (torn[i] && m0); }
        // speed of the air around a lump: mean of the drops already flying there
        unordered_map<long long, array<float, 4>> G; auto key = [](float x, float y, float z) { return ((long long)floorf(x / 1.5f) + 4000) * 100000000LL + ((long long)floorf(y / 1.5f) + 4000) * 10000LL + ((long long)floorf(z / 1.5f) + 4000); }; for (size_t i = 0; i < nd; i++) { float* d = &D[10 * i]; auto& c = G[key(d[0], d[1], d[2])]; for (int k = 0; k < 3; k++) c[k] += d[3 + k]; c[3] += 1; }
        // one dot for every small piece of the drifting pattern on the lump, so the same dots come back in the next picture
        int per = (f % 60) < 30 ? ((f % 60) >= 15 ? 0 : 1) : ((f % 60) < 45 ? 0 : 1); unordered_map<uint32_t, int> seen; size_t add = 0; for (size_t i = 0; i < nv; i++) { if (!wet[i]) continue; float *a = &A[6 * i], *v = &V[3 * i]; int u = (int)floorf(a[2 + 2 * per] * 7), w = (int)floorf(a[3 + 2 * per] * 7); uint32_t h = mixh(u * 73856093u ^ w * 19349663u ^ (uint32_t)per * 83492791u); if (++seen[h] > 2) continue; float r0 = (mixh(h + seen[h]) & 0xffff) / 65536.f, r1 = (mixh(h + 77 + seen[h]) & 0xffff) / 65536.f; if (r0 > .75f) continue; float s[4] = {0, 0, 0, 0}; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { auto it = G.find(key(v[0] + 1.5f * x, v[1] + 1.5f * y, v[2] + 1.5f * z)); if (it != G.end()) for (int k = 0; k < 4; k++) s[k] += it->second[k]; } float n = max(1.f, s[3]); bool pf = r0 < .014f; float d[10] = {v[0], v[1], v[2], s[0] / n, s[1] / n, s[3] > 0 ? s[2] / n : -6.f, pf ? .35f + .75f * r1 : .020f + .050f * r1 * r1, .3f, pf ? 3.f : 2.f, r1}; D.insert(D.end(), d, d + 10); add++; }
        vector<int> ix(nv, -1); size_t m = 0; for (size_t i = 0; i < nv; i++) if (!cut[i]) { ix[i] = m; if (m != i) { for (int k = 0; k < 3; k++) V[3 * m + k] = V[3 * i + k]; for (int k = 0; k < 6; k++) A[6 * m + k] = A[6 * i + k]; } m++; } size_t mf = 0; for (size_t q = 0; q < nf; q++) { if (cut[F[4 * q]]) continue; for (int k = 0; k < 4; k++) F[4 * mf + k] = ix[F[4 * q + k]]; mf++; }
        int ho[4] = {(int)m, (int)mf, (int)(D.size() / 10), 0}; g = fopen((out + nm).c_str(), "wb"); fwrite(ho, 4, 4, g); fwrite(V.data(), 12, m, g); fwrite(A.data(), 24, m, g); fwrite(F.data(), 16, mf, g); fwrite(D.data(), 40, D.size() / 10, g); fclose(g);
#pragma omp critical
        if (f % 6 == 0) printf("%d: %d lumps (%.0f m3) became %zu dots, %d hidden pockets, main volume sign %s\n", f, lumps, lost, add, pockets, M[mainc].vol > 0 ? "+" : "-");
    }
}
