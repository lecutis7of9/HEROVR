// HERO VR 0.0.83 SLINGSHOT: the two-hand pull-back state machine (include/spidy/slingshot.hpp).
#include "spidy/slingshot.hpp"
#include <cstdio>
#include <cstdlib>
using namespace spidy::slingshot;
static int failures = 0;
#define CHECK(c, msg) do { if (!(c)) { std::printf("FAIL: %s (line %d)\n", msg, __LINE__); ++failures; } } while (0)

struct Rig {
    Gesture g;
    float t = 0;
    bool enabled = true, tracked = true;
    float sq[2]{}, fwd[2]{.4f, .4f};
    Output last{};
    bool anyAim = false, anyJump = false, anyClaim = false;
    Output step(float dt = 1.f / 90) {
        Input in;
        in.seconds = dt; in.enabled = enabled; in.tracked = tracked;
        in.squeeze[0] = sq[0]; in.squeeze[1] = sq[1];
        in.forward[0] = fwd[0]; in.forward[1] = fwd[1];
        last = g.update(in);
        t += dt;
        anyAim |= last.aim; anyJump |= last.jump; anyClaim |= last.claimed;
        return last;
    }
    void run(float s) { for (float x = 0; x < s; x += 1.f / 90) step(); }
    void grips(float a, float b) { sq[0] = a; sq[1] = b; }
    void hands(float f) { fwd[0] = fwd[1] = f; }
};

int main() {
    { // the full gesture: both grips together, hands out, pull back, hold, let go
        Rig r;
        r.grips(1, 1); r.hands(.4f); r.run(.2f);
        CHECK(!r.anyAim && !r.anyClaim, "nothing before the pull");
        bool started = false;
        for (float f = .4f; f > .1f; f -= .01f) { r.hands(f); if (r.step().started) started = true; }
        CHECK(started, "pull back started the charge");
        CHECK(r.g.charging() && r.last.aim && r.last.claimed, "charging holds L2 and claims the grips");
        r.run(.3f);
        CHECK(r.anyJump && r.last.jump && r.last.aim, "X joins L2 after the lead");
        CHECK(r.last.charge > .5f, "pull of .3 m is over half charge");
        r.grips(0, 0);
        Output o = r.step();
        CHECK(o.released && o.why == Why::gripReleased && !o.aim && !o.jump, "letting go releases L2+X");
        r.step();
        CHECK(!r.g.claiming(), "claims end when both grips are up");
    }
    { // a single grip never does anything
        Rig r; r.grips(1, 0); r.run(1.0f);
        for (float f = .5f; f > .0f; f -= .01f) { r.hands(f); r.step(); }
        CHECK(!r.anyAim && !r.anyClaim && !r.g.engaged(), "one grip: nothing");
    }
    { // two grips pressed apart (> 0.5 s) never arm, even with a big pull
        Rig r; r.grips(1, 0); r.run(.8f); r.grips(1, 1); r.run(.1f);
        for (float f = .5f; f > .0f; f -= .01f) { r.hands(f); r.step(); }
        CHECK(!r.anyAim && !r.anyClaim, "slow second grip: nothing");
    }
    { // grips held with the hands already back (not out front): nothing
        Rig r; r.hands(.1f); r.grips(1, 1); r.run(.3f);
        for (float f = .1f; f > -.2f; f -= .01f) { r.hands(f); r.step(); }
        CHECK(!r.anyAim, "hands never out in front: nothing");
    }
    { // pull too late (after 1.5 s of both down) is ignored
        Rig r; r.grips(1, 1); r.hands(.4f); r.run(1.7f);
        for (float f = .4f; f > .0f; f -= .01f) { r.hands(f); r.step(); }
        CHECK(!r.anyAim && !r.anyClaim, "late pull: nothing");
    }
    { // one hand only pulled: no charge
        Rig r; r.grips(1, 1); r.hands(.4f); r.run(.2f);
        for (float f = .4f; f > .0f; f -= .01f) { r.fwd[0] = f; r.step(); }
        CHECK(!r.anyAim, "one hand pulled: avg pull ok but the other hand did not move");
    }
    { // a grip let go before the charge starts: cancelled, nothing sent, nothing claimed
        Rig r; r.grips(1, 1); r.hands(.4f); r.run(.3f);
        r.hands(.33f); r.step(); r.grips(0, 1); r.hands(.1f);
        Output o = r.step();
        CHECK(o.cancelled && !r.anyAim && !r.anyClaim, "released before charge: cancel, nothing sent");
        for (int i = 0; i < 20; ++i) { r.grips(0, 1); r.hands(.0f); r.step(); }
        CHECK(!r.anyAim && !r.anyClaim, "still nothing while the other grip stays");
    }
    { // hands go forward after the charge: let go (the game launches), grips stay claimed until released
        Rig r; r.grips(1, 1); r.hands(.45f); r.run(.2f);
        for (float f = .45f; f > .2f; f -= .01f) { r.hands(f); r.step(); }
        CHECK(r.g.charging(), "charging");
        bool rel = false;
        for (float f = .2f; f < .5f; f += .01f) { r.hands(f); if (r.step().released) { rel = true; break; } }
        CHECK(rel && r.last.why == Why::handsForward && !r.last.aim, "hands forward lets go");
        r.step();
        CHECK(r.last.claimed && !r.last.aim, "grips stay claimed, no keys");
        r.grips(0, 0); r.step();
        CHECK(!r.last.claimed, "free again after both grips up");
    }
    { // a gate failing while charging lets go at once
        Rig r; r.grips(1, 1); r.hands(.45f); r.run(.2f);
        for (float f = .45f; f > .2f; f -= .01f) { r.hands(f); r.step(); }
        r.enabled = false;
        Output o = r.step();
        CHECK(o.released && o.why == Why::gate && !o.aim && !o.jump, "gate failure releases the keys");
    }
    { // gates closed at the second press: no arming (e.g. in the air)
        Rig r; r.enabled = false; r.grips(1, 1); r.hands(.45f); r.run(.2f);
        for (float f = .45f; f > .0f; f -= .01f) { r.hands(f); r.step(); }
        CHECK(!r.anyAim && !r.anyClaim, "air / menu: nothing");
    }
    { // a hold is let go after maxHold
        Rig r; r.grips(1, 1); r.hands(.45f); r.run(.2f);
        for (float f = .45f; f > .2f; f -= .01f) { r.hands(f); r.step(); }
        bool rel = false;
        for (float s = 0; s < maxHold + 1 && !rel; s += 1.f / 90) rel = r.step().released;
        CHECK(rel && r.last.why == Why::timeout, "maxHold lets go");
    }
    { // a second slingshot is possible after letting go
        Rig r;
        for (int n = 0; n < 2; ++n) {
            r.anyAim = false;
            r.grips(1, 1); r.hands(.45f); r.run(.2f);
            for (float f = .45f; f > .2f; f -= .01f) { r.hands(f); r.step(); }
            CHECK(r.anyAim, "repeat charge");
            r.grips(0, 0); r.step(); r.step(); r.hands(.45f); r.step();
        }
    }
    if (failures) { std::printf("%d failure(s)\n", failures); return 1; }
    std::puts("slingshot tests passed");
    return 0;
}
