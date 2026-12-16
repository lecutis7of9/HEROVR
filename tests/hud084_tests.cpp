// HERO VR 0.0.84 HUD FIX: the camera pairing and scoring, marker anchors and depth, the held HUD. Standalone.
#include "spidy/hud084.hpp"
#include "spidy/native_view.hpp"
#include <cstdio>
#include <cstdlib>
#define CHECK(c) do { if(!(c)) { std::fprintf(stderr, "FAILED %s:%d %s\n", __FILE__, __LINE__, #c); std::exit(1); } } while(0)
using namespace spidy;
using namespace spidy::hud084;
namespace {
// A native view pose (rows right, down, forward, position) from an OpenXR-style pose (x right, y up, -z forward).
Mat4 nativePose(const Pose& p) {
    const Vec3 r = p.orientation.rotate({1, 0, 0}), u = p.orientation.rotate({0, 1, 0}), b = p.orientation.rotate({0, 0, 1});
    return {r.x, r.y, r.z, 0, -u.x, -u.y, -u.z, 0, -b.x, -b.y, -b.z, 0, p.position.x, p.position.y, p.position.z, 1};
}
constexpr float tl = -1.2f, tr = 1.0f, tu = 1.1f, td = -1.2f; // an eye's lens tangents (asymmetric on purpose)
Mat4 eyeVp(const Mat4& eye) {
    return multiply(projection(std::atan(tl), std::atan(tr), std::atan(td), std::atan(tu), .03f, 200.f), native_view::view(eye));
}
const float stockLens[4]{-.7f, .7f, -.39375f, .39375f}; // 16:9, about 70 degrees across
const float headLens[4]{-2.4f, 2.4f, -1.58f, 2.51f};    // the wide head view
// A marker of half size 'half' pixels on a 1280x720 layer where the camera sees 'world'.
bool regionFor(const Camera& c, Vec3 world, prompt_layer::Region& r, uint32_t half = 16) {
    float u{}, v{};
    if (!layerPlace(c, world, u, v) || u < .05f || u > .95f || v < .05f || v > .95f)
        return false;
    const uint32_t cx = static_cast<uint32_t>(u * 1280), cy = static_cast<uint32_t>(v * 720);
    r = {cx - half, cy - half, cx + half, cy + half, 4};
    return true;
}
// The game's stock camera on frame f: 3.5 m behind and 1 m over a hero walking along -z, turning (orbiting) with yaw(f).
Camera stockAt(int f) {
    const float yaw = .35f * std::sin(.03f * f);
    const Vec3 hero{0, 1.7f, -.08f * f};
    const Quat q = Quat::yaw(yaw);
    const Vec3 back = q.rotate({0, 0, 3.5f});
    return makeCamera(nativePose(Pose{hero + back + Vec3{0, 1.f, 0}, q}), stockLens);
}
Camera headAt(int f) {
    const float yaw = .35f * std::sin(.03f * f) + .1f; // the head looks a little elsewhere than the camera
    return makeCamera(nativePose(Pose{Vec3{0, 1.7f, -.08f * f}, Quat::yaw(yaw)}), headLens);
}
} // namespace
int main() {
    { // the ray through a layer place passes through the point that falls there
        const Camera c = stockAt(3);
        const Vec3 target{4, 9, -30};
        float u{}, v{};
        CHECK(layerPlace(c, target, u, v));
        Vec3 o{}, d{};
        CHECK(rayThrough(c, u, v, o, d));
        CHECK(length(d - normalized(target - o)) < 1e-4f);
        CHECK(!layerPlace(c, Vec3{0, 0, 50}, u, v)); // behind
        const float bad[4]{.7f, -.7f, -.4f, .4f};
        CHECK(!makeCamera(c.pose, bad).valid);
    }
    { // two rays from 2 m apart cross at the target's distance
        const Vec3 target{3, 2, -25};
        const Vec3 o1{0, 0, 0}, o2{2, 0, 0};
        float depth{};
        CHECK(crossDepth(o1, normalized(target - o1), o2, normalized(target - o2), depth));
        CHECK(std::abs(depth - length(target - o2)) < .05f);
        CHECK(!crossDepth(o1, normalized(target - o1), o1 + Vec3{.01f, 0, 0}, normalized(target - o1), depth)); // no baseline
    }
    { // the ring: the lag-th newest at or before a time
        CameraRing ring;
        for (int f = 0; f < 80; ++f) {
            CameraSample s;
            s.us = 1000 + 11111ull * f;
            s.cam[0] = stockAt(f);
            ring.push(s);
        }
        CameraSample got;
        CHECK(ring.at(1000 + 11111ull * 70 + 5, 0, got) && got.us == 1000 + 11111ull * 70);
        CHECK(ring.at(1000 + 11111ull * 70 + 5, 2, got) && got.us == 1000 + 11111ull * 68);
        CHECK(!ring.at(1000 + 11111ull * 10, 0, got)); // older than the ring keeps
    }
    { // B: the game projects a marker through its stock camera, one frame before the frame whose layer is read.
      // Scored live, game+1 wins; the marker's world point lands on its target; each eye shows it there.
        const Vec3 target{40, 30, -300}; // a far objective
        Tracker t;
        Calibrator calib;
        Camera prev[candidates]{};
        bool havePrev = false;
        for (int read = 0; read < 120; ++read) {
            const int f = 10 + read * 9; // a read each 9 frames (100 ms at 90 Hz)
            const Camera drawnWith = stockAt(f - 1);
            prompt_layer::Region r;
            if (!regionFor(drawnWith, target, r))
                continue;
            Camera cams[candidates];
            const Camera* ptr[candidates];
            float turn[candidates];
            for (uint32_t c = 0; c < candidates; ++c) {
                cams[c] = hypothesisOf(c) == 0 ? stockAt(f - static_cast<int>(lagOf(c))) : headAt(f - static_cast<int>(lagOf(c)));
                ptr[c] = &cams[c];
                turn[c] = havePrev ? degreesBetween(rowOf(prev[c].pose, 2), rowOf(cams[c].pose, 2)) : -1.f;
            }
            const uint32_t chosen = calib.choose(sourceAuto);
            t.read(&r, 1, 1280, 720, ptr, turn, chosen, 0, 1000000ull + read * 100000ull, calib);
            for (uint32_t c = 0; c < candidates; ++c)
                prev[c] = cams[c];
            havePrev = true;
        }
        CHECK(calib.informative() >= scoreMinSamples);
        CHECK(calib.choose(sourceAuto) == 1);                   // game+1
        CHECK(calib.score(1) < .1f);                            // the right camera: the direction hardly moves
        CHECK(calib.score(0) > calib.score(1) && calib.score(2) > calib.score(1)); // a frame off: it moves by the turn
        CHECK(calib.score(lags + 1) > calib.score(1) + 1.f);    // the head view: wrong
        CHECK(calib.choose(sourceHead) >= lags);                // forced
        CHECK(calib.choose(sourceGame) < lags);
        const Slot* s = nullptr;
        for (const auto& slot : t.slots())
            if (slot.used)
                s = &slot;
        CHECK(s && !s->hud && !s->edge && s->haveWorld && s->worldCandidate == 1);
        // the world point is on the (moving) target, crossed from the camera's orbit
        const int lastF = 10 + 119 * 9;
        const Vec3 now = target;
        // far: the crossing gives a long depth (300 m +- 25%); the direction is what matters
        CHECK(degreesBetween(s->world - rowOf(stockAt(lastF).pose, 3), now - rowOf(stockAt(lastF).pose, 3)) < .3f);
        // each eye, the head turned either way, sees it within a degree of the target's own direction
        for (float yaw : {-.4f, 0.f, .5f})
            for (float side : {-.032f, .032f}) {
                const Pose head{{0, 1.7f, -.08f * lastF}, Quat::yaw(yaw)};
                const Pose eye = compose(head, Pose{{side, 0, 0}, {}});
                const Mat4 vp = eyeVp(nativePose(eye));
                float rect[4], crop[4];
                const auto reg = regionOf(s->box, 1280, 720);
                if (!anchoredRect(vp, s->world, .1f, .1f, reg, 1280, 720, tl, tr, tu, td, 2000, 2000, rect, crop))
                    continue;
                float rt[4], ct[4];
                CHECK(anchoredRect(vp, now, .1f, .1f, reg, 1280, 720, tl, tr, tu, td, 2000, 2000, rt, ct));
                const float px = (rect[0] + rect[2]) * .5f - (rt[0] + rt[2]) * .5f;
                CHECK(std::abs(px) < 2000.f / (tr - tl) * .02f); // within about a degree
            }
        // its crop follows it into a newer frame of the layer
        float du{}, dv{};
        const Camera newer = stockAt(lastF + 4);
        CHECK(cropShift(newer, s->world, s->box, du, dv));
        float u{}, v{};
        CHECK(layerPlace(newer, now, u, v));
        CHECK(std::abs(s->box.cu() + du - u) < .02f && std::abs(s->box.cv() + dv - v) < .02f);
    }
    { // a near zip point (20 m): the game camera's orbit and the hero's walk cross its rays for its distance
        const Vec3 target{3, 6, -20};
        Tracker t;
        Calibrator calib;
        Camera prev[candidates]{};
        bool havePrev = false;
        const Slot* s = nullptr;
        for (int read = 0; read < 60; ++read) {
            const int f = 10 + read * 9;
            prompt_layer::Region r;
            if (!regionFor(stockAt(f - 1), target, r))
                continue;
            Camera cams[candidates];
            const Camera* ptr[candidates];
            float turn[candidates];
            for (uint32_t c = 0; c < candidates; ++c) {
                cams[c] = hypothesisOf(c) == 0 ? stockAt(f - static_cast<int>(lagOf(c))) : headAt(f - static_cast<int>(lagOf(c)));
                ptr[c] = &cams[c];
                turn[c] = havePrev ? degreesBetween(rowOf(prev[c].pose, 2), rowOf(cams[c].pose, 2)) : -1.f;
            }
            t.read(&r, 1, 1280, 720, ptr, turn, calib.choose(sourceGame), 0, 1000000ull + read * 100000ull, calib);
            for (uint32_t c = 0; c < candidates; ++c)
                prev[c] = cams[c];
            havePrev = true;
        }
        for (const auto& slot : t.slots())
            if (slot.used)
                s = &slot;
        CHECK(s && s->haveWorld && s->depthKnown && t.counts().crossed > 5);
        CHECK(length(s->world - target) < 1.5f); // not the 60 m default
    }
    { // A: a HUD bar stays put while the camera turns -> HUD; it shrinks from one end: its card does not move
        Tracker t;
        Calibrator calib;
        prompt_layer::Region bar{40, 600, 360, 640, 20};
        Camera cams[candidates];
        const Camera* ptr[candidates];
        float turn[candidates];
        for (uint32_t c = 0; c < candidates; ++c) {
            cams[c] = stockAt(0);
            ptr[c] = &cams[c];
            turn[c] = 5.f;
        }
        uint64_t us = 1000000;
        for (int i = 0; i < 6; ++i, us += 100000)
            t.read(&bar, 1, 1280, 720, ptr, turn, 1, 0, us, calib);
        const Slot* s = nullptr;
        for (const auto& slot : t.slots())
            if (slot.used)
                s = &slot;
        CHECK(s && s->hud && s->votes < 0);
        const Box held = s->hold;
        // shrinks from its right end (health lost): the held crop stays the same for a while...
        prompt_layer::Region less{40, 600, 200, 640, 12};
        t.read(&less, 1, 1280, 720, ptr, turn, 1, 0, us, calib);
        us += 100000;
        CHECK(std::abs(s->hold.u1 - held.u1) < 1e-6f && std::abs(s->hold.u0 - held.u0) < 1e-6f);
        // ...then shrinks; the bar's left end is drawn at the same place either way (one fixed map, no jitter)
        for (int i = 0; i < 20; ++i, us += 100000)
            t.read(&less, 1, 1280, 720, ptr, turn, 1, 0, us, calib);
        CHECK(s->hold.u1 < held.u1);
        const Mat4 head = nativePose(Pose{{0, 1.7f, 0}, {}});
        const Mat4 vp = eyeVp(head);
        float r1[4], c1[4], r2[4], c2[4], tw{}, th{};
        hudSize(held.w(), held.h(), 16.f / 9, 100, tw, th);
        CHECK(anchoredRect(vp, hudPoint(head, held.cu(), held.cv(), 16.f / 9, 100), tw, th, regionOf(held, 1280, 720), 1280, 720,
                           tl, tr, tu, td, 2000, 2000, r1, c1));
        hudSize(s->hold.w(), s->hold.h(), 16.f / 9, 100, tw, th);
        CHECK(anchoredRect(vp, hudPoint(head, s->hold.cu(), s->hold.cv(), 16.f / 9, 100), tw, th, regionOf(s->hold, 1280, 720),
                           1280, 720, tl, tr, tu, td, 2000, 2000, r2, c2));
        CHECK(std::abs(r1[0] - r2[0]) < 3.f && std::abs(r1[1] - r2[1]) < 3.f && std::abs(r1[3] - r2[3]) < 3.f);
        // the HUD frame's corners stay inside a Quest 3 eye's comfortable view (under 35 degrees out)
        const Vec3 corner = hudPoint(head, 0.f, 1.f, 16.f / 9, 100) - rowOf(head, 3);
        CHECK(degreesBetween(corner, rowOf(head, 2)) < 35.f);
        // the HUD map is head-locked: the same head-relative place whatever way the head points
        const Mat4 turned = nativePose(Pose{{3, 1.7f, 2}, Quat::yaw(1.1f)});
        const Vec3 p = hudPoint(turned, .2f, .8f, 16.f / 9, 100) - rowOf(turned, 3);
        const Vec3 q = hudPoint(head, .2f, .8f, 16.f / 9, 100) - rowOf(head, 3);
        CHECK(std::abs(dot(p, rowOf(turned, 0)) - dot(q, rowOf(head, 0))) < 1e-4f);
        CHECK(std::abs(dot(p, rowOf(turned, 2)) - dot(q, rowOf(head, 2))) < 1e-4f);
    }
    { // a small piece the game clamps to the screen's edge is a direction: never anchored in the world
        CHECK(atEdge(Box{.0f, .4f, .04f, .47f}));
        CHECK(!atEdge(Box{.0f, .4f, .3f, .5f})); // a wide panel at the edge is not
        CHECK(!atEdge(Box{.5f, .4f, .54f, .47f}));
        CHECK(inBand(Box{.02f, .8f, .2f, .9f}) && !inBand(Box{.45f, .45f, .5f, .5f}));
    }
    { // the size setting is clamped; a marker card is at least minMarkerTan tall
        Vec3 a = hudPoint(nativePose(Pose{}), 1.f, .5f, 16.f / 9, 10), b = hudPoint(nativePose(Pose{}), 1.f, .5f, 16.f / 9, sizeLow);
        CHECK(length(a - b) < 1e-5f);
        float tw{}, th{};
        markerSize(makeCamera(nativePose(Pose{}), stockLens), Box{.5f, .5f, .505f, .505f}, tw, th);
        CHECK(std::abs(th - minMarkerTan) < 1e-5f && tw > 0);
        const auto r = regionOf(Box{.99f, .5f, 1.f, .6f}, 1280, 720, .05f, 0, 6);
        CHECK(r.x1 == 1280 && r.x0 <= 1280);
    }
    std::puts("hud084 tests passed");
    return 0;
}
