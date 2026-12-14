// HERO VR 0.0.85 WINDOWS (TEST): the one full-model distance for all three views, its bands. Standalone.
#include "spidy/window_fix085.hpp"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#define CHECK(c) do { if(!(c)) { std::fprintf(stderr, "FAILED %s:%d %s\n", __FILE__, __LINE__, #c); std::exit(1); } } while(0)
using namespace spidy::window_fix085;
int main() {
    CHECK(sanitizedReach(50) == reachLow);
    CHECK(sanitizedReach(1000) == reachHigh);
    CHECK(sanitizedReach(250) == 250);
    CHECK(reachDefault >= reachLow && reachDefault <= reachHigh);
    // The eyes' 145 m and the game view's narrower-lens 153.738 m get the SAME distance.
    const float eye = uniformTarget(145.f, 153.738f, 200), game = uniformTarget(153.738f, 153.738f, 200);
    CHECK(std::fabs(eye - game) < 1e-3f);
    CHECK(std::fabs(game - 307.476f) < .01f);
    // Never below a view's own distance; 100 percent is the game's (largest) distance.
    CHECK(uniformTarget(145.f, 0.f, 100) == 145.f);
    CHECK(uniformTarget(145.f, 145.f, 100) == 145.f);
    CHECK(uniformTarget(160.f, 150.f, 100) == 160.f);
    // Out-of-range input is passed through untouched; the target is capped.
    CHECK(uniformTarget(0.f, 145.f, 200) == 0.f);
    CHECK(std::isnan(uniformTarget(NAN, 145.f, 200)));
    CHECK(uniformTarget(4000.f, 0.f, 400) == 4000.f); // own above the cap: never lowered
    CHECK(uniformTarget(900.f, 0.f, 400) == targetMax);
    CHECK(uniformTarget(145.f, NAN, 300) == 435.f);
    CHECK(!usable(0.5f) && usable(145.f) && !usable(INFINITY));
    // Bands.
    CHECK(band(10.f) == 0 && band(149.9f) == 0 && band(150.f) == 1 && band(249.f) == 1 && band(250.f) == 2 &&
          band(399.f) == 2 && band(400.f) == 3 && band(NAN) == 0);
    CHECK(bandName(3)[0] == '4');
    // The HQ switch entry as dumped from 2.810.0.0 (16 bytes).
    CHECK(sizeof(hqSwitchBytes) == 16 && hqSwitchBytes[0] == 0x48 && hqSwitchBytes[15] == 0x55);
    std::puts("window_fix085 tests passed");
    return 0;
}
