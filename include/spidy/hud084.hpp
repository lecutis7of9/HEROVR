#pragma once
// SM2 VR (port of SpidyVR to Marvel's Spider-Man 2). GPLv3, as SpidyVR.
// HERO VR 0.0.84 HUD FIX (TEST). The player: "A and B we never fixed it" -
//   A) the health / focus / minimap / abilities HUD should sit still and readable in view; it floated and jittered,
//   B) world UI (objective diamond, waypoints, POI icons, the webzip circle, enemy icons, prompts) must stay on its real
//      place in the world; it ran off to the side or followed the head.
// What the earlier tries got wrong (see docs/084-HUD-FIX-TEST.md for the full history):
//  * 0.0.83 (cut21 cards, still live): every lit piece of the game's UI layer is a card at its flat-screen place in each
//    eye's lens, so ALL of it is head-locked (B follows the head), and a card's place and size come straight from that
//    piece's 100 ms alpha box (and a size cap that changes with it), so a bar that shrinks or a minimap that turns moves
//    and rescales its card (A jitters).
//  * cut23/cut24: markers re-aimed from the HEAD lens. cut24 paired the pixels with the head of their frame and held
//    them 1024 m out: still dragged with the head - the head is not (or not only) the camera the UI is projected from.
//  * 82.1: the game camera's pose with a GUESSED 72 degree lens (the main view's lens is the head's in VR, so its
//    16:9 check failed every time), the NEWEST camera pose (not the one the pixels were drawn with: during a turn the
//    anchor swings with the head), a fixed 40 m depth (wrong for close enemies and zip points), crops from a 100 ms old
//    box on a texture copied every present (the icon walks out of its card), and the health / map on a lazy panel that
//    drifts and glides after turns.
// 0.0.84:
//  * Every frame's cameras are kept with a time stamp (stereo_probe submit: the game's own stock camera descriptor -
//    pose AND lens, +0x400..+0x40c - and the head view it is replaced with), and every alpha read-back of the layer
//    carries the time it was copied. A piece is read through the camera of its own frame, never a newer one.
//  * Which camera the game's UI is projected through (its stock camera or the head view) and how many frames the
//    presented layer trails the submit are not known for SM2. Both, at lags 0-3, are scored live: a world marker read
//    through the right camera keeps one world direction while that camera turns; the best is used, the stock camera
//    one frame back until there is evidence. live.txt hud_source forces one. The log says which won and by how much.
//  * Depth: a marker's rays from successive reads (the game's camera orbits and travels) are crossed for its distance;
//    until they give one, 60 m (rays that stay parallel over a long baseline push it out: a far objective). The
//    marker is then a point in the game's world, drawn from each eye's own
//    view-projection every frame (right in both eyes, still when the head turns).
//  * Its crop follows it: where its world point falls in the layer NOW (the newest copied frame, the same camera and
//    lag) is where its pixels are cut from, so the icon does not walk out of its card.
//  * HUD (screen-fixed pieces: votes from the camera turning while the piece stays put, the layer's outer band as the
//    prior; anything the game clamps to the screen edge): one fixed linear map of the whole layer into a head-locked
//    frame 1.5 m out, about 58 degrees wide - pulled in so the corners are readable - each piece's crop held (grows at
//    once, shrinks after 1.5 s). The map never changes, so a shrinking bar or a turning minimap shows its pixels where
//    they are: no jitter, no lazy follow.
// Only the game's own UI pixels; no art of ours. Pure and allocation-free; reads and writes nothing of the game.
#include "math.hpp"
#include "prompt_layer.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>

namespace spidy::hud084 {
// live.txt hud_fix (SpidyHudFix 5841): 0 on, 1 off (0.0.83's head-locked cut21 cards, unchanged; the 0.0.85 default
// until it is tried in a headset - the wrist row VR SETTINGS > GRAPHICS > HUD FIX turns it on).
enum Fix : uint32_t { fixOn = 0, fixOff = 1 };
inline constexpr uint32_t fixDefault = fixOff;
// live.txt hud_source (SpidyHudSource 5842): which camera the game's UI layer is read through. 0 auto (scored live),
// 1 game (its stock camera), 2 head (the head view the mod gives the engine).
enum Source : uint32_t { sourceAuto = 0, sourceGame = 1, sourceHead = 2 };
// live.txt hud_frame_size (SpidyHudFrameSize 5843; hud_size is HUD SCALE's): the HUD frame's size, percent.
inline constexpr uint32_t sizeLow = 60, sizeHigh = 150, sizeDefault = 100;

inline constexpr uint32_t hypotheses = 2; // 0 the game's stock camera, 1 the head view
inline constexpr uint32_t lags = 4;       // frames the presented layer may trail the newest submit
inline constexpr uint32_t candidates = hypotheses * lags;
inline constexpr uint32_t defaultCandidate = 0 * lags + 1; // the stock camera, one frame back
inline uint32_t hypothesisOf(uint32_t c) { return c / lags; }
inline uint32_t lagOf(uint32_t c) { return c % lags; }

// HUD frame: the layer's width spans 2 * hudHalfTan * size% (tangent units) 1.5 m in front of the head, its height by
// the layer's shape, hudDrop lower.
inline constexpr float hudHalfTan = .56f; // about 58 degrees across at 100%
inline constexpr float hudDrop = .04f;
inline constexpr float hudMetres = 1.5f;
inline constexpr uint64_t holdShrinkUs = 1500000; // a HUD crop shrinks after its piece has been smaller this long
// Markers.
inline constexpr float defaultDepth = 60.f, minDepth = 2.f, maxDepth = 3000.f;
inline constexpr float minCrossDegrees = .8f, minBaseline = .25f;
inline constexpr float minMarkerTan = .035f; // a marker card at least this tall (about 2 degrees)
inline constexpr uint32_t padPixels = 6;
inline constexpr float maxShift = .3f; // a crop moves at most this part of the layer from where it was read
// Pieces.
inline constexpr uint64_t slotMaxAgeUs = 350000;
inline constexpr float matchU = .08f, matchV = .12f;
inline constexpr float bandU = .2f, bandV = .14f;
inline constexpr float edgeFrac = .015f, edgeMaxW = .1f, edgeMaxH = .16f;
inline constexpr int voteMax = 4;
inline constexpr float voteTurnDegrees = 3.f, stillFrac = .006f, movedFrac = .02f;
// Scoring.
inline constexpr float scoreTurnDegrees = 2.f, scoreCapDegrees = 20.f, scoreRate = .05f;
inline constexpr uint32_t scoreMinSamples = 25;
inline constexpr float switchRatio = .75f, switchMargin = .1f;

// A camera of one frame: a native view pose (rows right, down, forward, position, in the game's world) and its lens
// tangents as the view descriptor keeps them (+0x400 left, +0x404 right, +0x408 top, +0x40c bottom; along the pose's
// right and DOWN axes, so left < right and top < bottom, as native_view::valid requires).
struct Camera {
    Mat4 pose{};
    float lens[4]{};
    bool valid{};
};
inline bool usableLens(const float l[4]) {
    for (int i = 0; i < 4; ++i)
        if (!std::isfinite(l[i]) || std::abs(l[i]) > 20.f)
            return false;
    return l[1] - l[0] > .2f && l[3] - l[2] > .2f;
}
inline Camera makeCamera(const Mat4& pose, const float lens[4]) {
    Camera c;
    c.pose = pose;
    for (int i = 0; i < 4; ++i)
        c.lens[i] = lens[i];
    c.valid = usableLens(lens);
    for (float v : pose)
        c.valid = c.valid && std::isfinite(v);
    return c;
}
struct CameraSample {
    uint64_t us{}; // when the frame was submitted (hud084::nowUs)
    Camera cam[hypotheses]{};
};
// The newest frames' cameras (written on the game's main thread under a lock, stereo_probe.cpp).
class CameraRing {
public:
    static constexpr uint32_t size = 64;
    void push(const CameraSample& s) {
        ring_[next_ % size] = s;
        ++next_;
    }
    // The lag-th newest sample at or before 'us' (lag 0: the newest of them).
    bool at(uint64_t us, uint32_t lag, CameraSample& out) const {
        uint32_t seen = 0;
        const uint64_t n = std::min<uint64_t>(next_, size);
        for (uint64_t i = 0; i < n; ++i) {
            const auto& s = ring_[(next_ - 1 - i) % size];
            if (s.us > us)
                continue;
            if (seen++ == lag) {
                out = s;
                return true;
            }
        }
        return false;
    }
    uint64_t pushed() const { return next_; }
    void clear() { next_ = 0; }

private:
    std::array<CameraSample, size> ring_{};
    uint64_t next_{};
};

inline Vec3 rowOf(const Mat4& m, int r) { return {m[r * 4], m[r * 4 + 1], m[r * 4 + 2]}; }
// The ray from a camera through the layer place (u right, v down, 0..1).
inline bool rayThrough(const Camera& c, float u, float v, Vec3& origin, Vec3& dir) {
    if (!c.valid || !std::isfinite(u) || !std::isfinite(v))
        return false;
    const float tx = c.lens[0] + u * (c.lens[1] - c.lens[0]);
    const float ty = c.lens[2] + v * (c.lens[3] - c.lens[2]);
    dir = normalized(rowOf(c.pose, 2) + rowOf(c.pose, 0) * tx + rowOf(c.pose, 1) * ty);
    origin = rowOf(c.pose, 3);
    return finite(dir) && finite(origin);
}
// Where a world point falls in the camera's layer (u, v); false behind it.
inline bool layerPlace(const Camera& c, Vec3 world, float& u, float& v) {
    if (!c.valid || !finite(world))
        return false;
    const Vec3 d = world - rowOf(c.pose, 3);
    const float z = dot(d, rowOf(c.pose, 2));
    if (!(z > .05f))
        return false;
    const float tx = dot(d, rowOf(c.pose, 0)) / z, ty = dot(d, rowOf(c.pose, 1)) / z;
    u = (tx - c.lens[0]) / (c.lens[1] - c.lens[0]);
    v = (ty - c.lens[2]) / (c.lens[3] - c.lens[2]);
    return std::isfinite(u) && std::isfinite(v);
}
inline float degreesBetween(Vec3 a, Vec3 b) {
    return std::acos(std::clamp(dot(normalized(a), normalized(b)), -1.f, 1.f)) * 57.2957795f;
}
// The distance along ray 2 to where it passes closest to ray 1 (unit directions); false when they are too near
// parallel or too close together to say, or the crossing is not ahead of both.
inline bool crossDepth(Vec3 o1, Vec3 d1, Vec3 o2, Vec3 d2, float& depth) {
    const Vec3 w0 = o1 - o2;
    const float b = dot(d1, d2), d = dot(d1, w0), e = dot(d2, w0);
    const float denom = 1.f - b * b;
    const float s = std::sin(minCrossDegrees / 57.2957795f);
    if (!(denom > s * s) || !(length(w0) > minBaseline))
        return false;
    const float sc = (b * e - d) / denom, tc = (e - b * d) / denom;
    if (!(sc > 0) || !(tc >= minDepth) || !(tc <= maxDepth))
        return false;
    const Vec3 p1 = o1 + d1 * sc, p2 = o2 + d2 * tc;
    if (!(length(p1 - p2) < .1f * tc + 1.f))
        return false;
    depth = tc;
    return true;
}

// Two near-parallel rays from places at least farBaseline apart (across the rays): the point is at least this far
// (the baseline over the smallest angle the layer's pixels can tell, farNoiseDegrees). A far objective then goes far
// instead of sitting at the 60 m default (where the camera-to-head offset would show as about a degree).
inline constexpr float farBaseline = .75f, farNoiseDegrees = .2f;
inline bool farBound(Vec3 o1, Vec3 d1, Vec3 o2, Vec3 d2, float& bound) {
    const Vec3 w0 = o1 - o2;
    const Vec3 across = w0 - d2 * dot(w0, d2);
    const float angle = degreesBetween(d1, d2);
    if (!(length(across) >= farBaseline) || !(angle < minCrossDegrees))
        return false;
    bound = std::min(maxDepth, length(across) / std::tan(std::max(angle, farNoiseDegrees) / 57.2957795f));
    return std::isfinite(bound) && bound > minDepth;
}

// Which camera/lag reads the layer right: each scores how far a marker's world direction moved between two reads
// while the cameras turned (the right one: about 0 for anything far; a wrong one: about the turn).
class Calibrator {
public:
    void note(uint32_t c, float degrees) {
        if (c >= candidates || !std::isfinite(degrees))
            return;
        const float e = std::min(degrees, scoreCapDegrees);
        score_[c] = n_[c] ? score_[c] + (e - score_[c]) * scoreRate : e;
        ++n_[c];
    }
    void sampleDone() { ++samples_; }
    // The candidate to use, given live.txt hud_source.
    uint32_t choose(uint32_t source) {
        const uint32_t lo = source == sourceHead ? lags : 0, hi = source == sourceGame ? lags : candidates;
        if (chosen_ < lo || chosen_ >= hi)
            chosen_ = source == sourceHead ? lags + lagOf(defaultCandidate) : defaultCandidate;
        if (samples_ < scoreMinSamples)
            return chosen_;
        uint32_t best = chosen_;
        for (uint32_t c = lo; c < hi; ++c)
            if (n_[c] >= scoreMinSamples && (n_[best] < scoreMinSamples || score_[c] < score_[best]))
                best = c;
        if (best != chosen_ &&
            (n_[chosen_] < scoreMinSamples || score_[best] < score_[chosen_] * switchRatio - switchMargin)) {
            chosen_ = best;
            ++switches_;
        }
        return chosen_;
    }
    float score(uint32_t c) const { return c < candidates ? score_[c] : 0.f; }
    uint32_t samples(uint32_t c) const { return c < candidates ? n_[c] : 0; }
    uint32_t informative() const { return samples_; }
    uint32_t switches() const { return switches_; }
    uint32_t chosen() const { return chosen_; }
    void clear() { *this = {}; }

private:
    std::array<float, candidates> score_{};
    std::array<uint32_t, candidates> n_{};
    uint32_t samples_{}, switches_{}, chosen_{defaultCandidate};
};

struct Box {
    float u0{}, v0{}, u1{}, v1{}; // layer fractions
    float cu() const { return (u0 + u1) * .5f; }
    float cv() const { return (v0 + v1) * .5f; }
    float w() const { return u1 - u0; }
    float h() const { return v1 - v0; }
};
inline Box boxOf(const prompt_layer::Region& r, uint32_t W, uint32_t H) {
    return {static_cast<float>(r.x0) / W, static_cast<float>(r.y0) / H, static_cast<float>(r.x1) / W,
            static_cast<float>(r.y1) / H};
}
inline bool inBand(const Box& b) {
    return b.cu() < bandU || b.cu() > 1 - bandU || b.cv() < bandV || b.cv() > 1 - bandV;
}
// A small piece against the layer's edge: an off-screen marker the game clamps there, a direction, not a place.
inline bool atEdge(const Box& b) {
    return b.w() < edgeMaxW && b.h() < edgeMaxH &&
           (b.u0 < edgeFrac || b.u1 > 1 - edgeFrac || b.v0 < edgeFrac || b.v1 > 1 - edgeFrac);
}

struct Slot {
    bool used{}, hud{}, edge{};
    int votes{}; // > 0 marker, < 0 HUD
    uint64_t lastUs{}, captureUs{}, smallerSinceUs{};
    Box box{};  // the latest read
    Box hold{}; // HUD: the held crop
    // Markers: each candidate's ray of the previous read, the chosen one's world point.
    std::array<Vec3, candidates> rayO{}, rayD{};
    std::array<bool, candidates> rayOk{};
    bool haveWorld{}, depthKnown{};
    float depth{defaultDepth};
    Vec3 world{};
    uint32_t worldCandidate{candidates};
    // The chosen candidate's reference ray (up to refMaxUs old): a longer baseline than the previous read's.
    Vec3 refO{}, refD{};
    uint64_t refUs{};
    bool refOk{};
};
inline constexpr uint64_t refMaxUs = 3000000;
struct Counts {
    uint64_t reads{}, pieces{}, created{}, dropped{}, crossed{}, pushedFar{}, noCamera{}, votesHud{}, votesMarker{};
};

// The layer's pieces across its alpha reads: matched, classed, held (HUD) or anchored (markers).
class Tracker {
public:
    static constexpr uint32_t most = prompt_layer::maxCards;
    // One fresh read. cams[c]: candidate c's camera of the read's frame (nullptr: none). turn[c]: how far that camera
    // turned since the previous read (degrees; negative: unknown). chosen: the candidate used.
    void read(const prompt_layer::Region* pieces, uint32_t n, uint32_t W, uint32_t H, const Camera* const cams[candidates],
              const float turn[candidates], uint32_t chosen, uint64_t captureUs, uint64_t nowUs, Calibrator& calib) {
        ++c_.reads;
        if (!W || !H)
            return;
        float maxTurn = -1.f;
        for (uint32_t c = 0; c < candidates; ++c)
            maxTurn = std::max(maxTurn, turn[c]);
        const bool informative = maxTurn >= scoreTurnDegrees;
        bool scored = false;
        std::array<bool, most> taken{};
        for (uint32_t i = 0; i < n && i < most; ++i) {
            const auto& r = pieces[i];
            if (r.x1 <= r.x0 || r.y1 <= r.y0 || r.x1 > W || r.y1 > H)
                continue;
            ++c_.pieces;
            const Box b = boxOf(r, W, H);
            int best = -1;
            float bestD = 1e9f;
            for (uint32_t j = 0; j < most; ++j) {
                if (!slots_[j].used || taken[j])
                    continue;
                const float du = std::abs(slots_[j].box.cu() - b.cu()) / matchU,
                            dv = std::abs(slots_[j].box.cv() - b.cv()) / matchV;
                if (du < 1.f && dv < 1.f && du + dv < bestD) {
                    bestD = du + dv;
                    best = static_cast<int>(j);
                }
            }
            const bool fresh = best < 0;
            if (fresh) {
                int pick = -1;
                for (uint32_t j = 0; j < most && pick < 0; ++j)
                    if (!slots_[j].used && !taken[j])
                        pick = static_cast<int>(j);
                if (pick < 0)
                    for (uint32_t j = 0; j < most; ++j)
                        if (!taken[j] && (pick < 0 || slots_[j].lastUs < slots_[pick].lastUs))
                            pick = static_cast<int>(j);
                if (pick < 0)
                    continue;
                slots_[pick] = {};
                slots_[pick].used = true;
                slots_[pick].hold = b;
                slots_[pick].votes = inBand(b) ? -1 : 1; // the prior
                best = pick;
                ++c_.created;
            }
            Slot& s = slots_[best];
            taken[best] = true;
            // Votes: the chosen camera turned and the piece stayed (HUD) or moved (a marker).
            if (!fresh && chosen < candidates && turn[chosen] >= voteTurnDegrees) {
                const float stillU = std::min(std::abs(b.u0 - s.box.u0), std::abs(b.u1 - s.box.u1));
                const float stillV = std::min(std::abs(b.v0 - s.box.v0), std::abs(b.v1 - s.box.v1));
                const float moved = std::max(std::abs(b.cu() - s.box.cu()), std::abs(b.cv() - s.box.cv()));
                if (stillU < stillFrac && stillV < stillFrac) {
                    s.votes = std::max(-voteMax, s.votes - 1);
                    ++c_.votesHud;
                } else if (moved > movedFrac) {
                    s.votes = std::min(voteMax, s.votes + 1);
                    ++c_.votesMarker;
                }
            }
            s.edge = atEdge(b);
            s.hud = s.votes < 0;
            // The HUD crop: grows at once, shrinks once the piece has been smaller for holdShrinkUs.
            if (fresh || !s.hud) {
                s.hold = b;
                s.smallerSinceUs = 0;
            } else {
                Box grown{std::min(s.hold.u0, b.u0), std::min(s.hold.v0, b.v0), std::max(s.hold.u1, b.u1),
                          std::max(s.hold.v1, b.v1)};
                const bool smaller = b.u0 > s.hold.u0 + 1e-4f || b.v0 > s.hold.v0 + 1e-4f || b.u1 < s.hold.u1 - 1e-4f ||
                                     b.v1 < s.hold.v1 - 1e-4f;
                if (!smaller)
                    s.smallerSinceUs = 0;
                else if (!s.smallerSinceUs)
                    s.smallerSinceUs = nowUs ? nowUs : 1;
                if (smaller && nowUs - s.smallerSinceUs >= holdShrinkUs) {
                    grown = b;
                    s.smallerSinceUs = 0;
                }
                s.hold = grown;
            }
            // Markers: each candidate's ray; the score; the chosen one's world point.
            std::array<Vec3, candidates> o{}, d{};
            std::array<bool, candidates> ok{};
            for (uint32_t c = 0; c < candidates; ++c)
                ok[c] = cams[c] && rayThrough(*cams[c], b.cu(), b.cv(), o[c], d[c]);
            if (!s.hud && !s.edge && !fresh && informative) {
                for (uint32_t c = 0; c < candidates; ++c)
                    if (ok[c] && s.rayOk[c])
                        calib.note(c, degreesBetween(s.rayD[c], d[c]));
                scored = true;
            }
            if (!s.hud && !s.edge) {
                if (chosen < candidates && ok[chosen]) {
                    if (s.worldCandidate != chosen) { // a new camera choice: start over on its rays
                        s.depthKnown = false;
                        s.depth = defaultDepth;
                        s.haveWorld = false;
                        s.refOk = false;
                    } else if (s.rayOk[chosen] || s.refOk) {
                        float depth{};
                        const bool crossed =
                            (s.rayOk[chosen] && crossDepth(s.rayO[chosen], s.rayD[chosen], o[chosen], d[chosen], depth)) ||
                            (s.refOk && crossDepth(s.refO, s.refD, o[chosen], d[chosen], depth));
                        if (crossed) {
                            ++c_.crossed;
                            s.depth = s.depthKnown
                                          ? std::exp(std::log(s.depth) + (std::log(depth) - std::log(s.depth)) * .35f)
                                          : depth;
                            s.depthKnown = true;
                        } else if (s.refOk && farBound(s.refO, s.refD, o[chosen], d[chosen], depth) && depth > s.depth) {
                            ++c_.pushedFar;
                            s.depth = std::exp(std::log(s.depth) + (std::log(depth) - std::log(s.depth)) * .5f);
                        }
                    }
                    if (!s.refOk || s.worldCandidate != chosen || nowUs > s.refUs + refMaxUs) {
                        s.refO = o[chosen];
                        s.refD = d[chosen];
                        s.refUs = nowUs;
                        s.refOk = true;
                    }
                    const Vec3 target = o[chosen] + d[chosen] * s.depth;
                    s.world = s.haveWorld && s.worldCandidate == chosen ? s.world + (target - s.world) * .6f : target;
                    s.haveWorld = finite(s.world);
                    s.worldCandidate = chosen;
                } else {
                    ++c_.noCamera;
                }
            }
            s.rayO = o;
            s.rayD = d;
            s.rayOk = ok;
            s.box = b;
            s.lastUs = nowUs;
            s.captureUs = captureUs;
        }
        if (scored)
            calib.sampleDone();
        for (auto& s : slots_)
            if (s.used && nowUs > s.lastUs + slotMaxAgeUs) {
                s = {};
                ++c_.dropped;
            }
    }
    const std::array<Slot, most>& slots() const { return slots_; }
    void clear() { slots_ = {}; }
    const Counts& counts() const { return c_; }

private:
    std::array<Slot, most> slots_{};
    Counts c_{};
};

// A HUD piece's place: the layer place (u, v) on the head-locked frame, a point hudMetres from the head (a native
// pose: rows right, down, forward, position); and its card's tangent size for a box (w, h layer fractions).
inline Vec3 hudPoint(const Mat4& head, float u, float v, float aspect, uint32_t sizePercent) {
    const float k = static_cast<float>(std::clamp(sizePercent, sizeLow, sizeHigh)) * .01f;
    const float halfW = hudHalfTan * k, halfH = halfW / (aspect > .1f ? aspect : 16.f / 9);
    const float tx = (u * 2 - 1) * halfW, ty = (v * 2 - 1) * halfH + hudDrop; // down positive
    return rowOf(head, 3) + (rowOf(head, 2) + rowOf(head, 0) * tx + rowOf(head, 1) * ty) * hudMetres;
}
inline void hudSize(float w, float h, float aspect, uint32_t sizePercent, float& tw, float& th) {
    const float k = static_cast<float>(std::clamp(sizePercent, sizeLow, sizeHigh)) * .01f;
    const float halfW = hudHalfTan * k, halfH = halfW / (aspect > .1f ? aspect : 16.f / 9);
    tw = w * 2 * halfW;
    th = h * 2 * halfH;
}
// A marker's card: its box's angular size through the camera it was read with, at least minMarkerTan tall.
inline void markerSize(const Camera& c, const Box& b, float& tw, float& th) {
    tw = b.w() * std::abs(c.lens[1] - c.lens[0]);
    th = b.h() * std::abs(c.lens[3] - c.lens[2]);
    if (th > 1e-6f && th < minMarkerTan) {
        const float grow = minMarkerTan / th;
        tw *= grow;
        th *= grow;
    }
}
// A box as layer pixels, moved by (du, dv), padded, inside the layer.
inline prompt_layer::Region regionOf(const Box& b, uint32_t W, uint32_t H, float du = 0, float dv = 0,
                                     uint32_t pad = 0) {
    const float p = static_cast<float>(pad);
    const float x0 = (b.u0 + du) * W - p, x1 = (b.u1 + du) * W + p;
    const float y0 = (b.v0 + dv) * H - p, y1 = (b.v1 + dv) * H + p;
    prompt_layer::Region r;
    r.x0 = static_cast<uint32_t>(std::clamp(x0, 0.f, static_cast<float>(W)));
    r.x1 = static_cast<uint32_t>(std::clamp(x1, 0.f, static_cast<float>(W)));
    r.y0 = static_cast<uint32_t>(std::clamp(y0, 0.f, static_cast<float>(H)));
    r.y1 = static_cast<uint32_t>(std::clamp(y1, 0.f, static_cast<float>(H)));
    return r;
}
// Where the marker's pixels are in the layer now: its world point through the camera of the newest copied frame;
// the shift from where it was read, capped (false: no prediction, keep the read's place).
inline bool cropShift(const Camera& now, Vec3 world, const Box& read, float& du, float& dv) {
    du = dv = 0;
    float u{}, v{};
    if (!layerPlace(now, world, u, v))
        return false;
    du = u - read.cu();
    dv = v - read.cv();
    if (!(std::abs(du) <= maxShift) || !(std::abs(dv) <= maxShift)) {
        du = dv = 0;
        return false;
    }
    return true;
}

// A card of tangent size (tw, th) centred on the world point 'at' in one eye's pixels (82.1's anchoredRect, kept):
// the eye's row-major view-projection vp, its tangents (left, right, up, down; left and down negative) and size;
// the crop {u0, v0, u1, v1} of the layer follows the region, cut by the view's edge. False behind the eye, under
// 8 pixels, or off the view.
inline bool anchoredRect(const Mat4& vp, Vec3 at, float tw, float th, const prompt_layer::Region& r, uint32_t layerW,
                         uint32_t layerH, float tanLeft, float tanRight, float tanUp, float tanDown, unsigned width,
                         unsigned height, float rect[4], float crop[4]) {
    rect[0] = rect[1] = rect[2] = rect[3] = 0;
    crop[0] = crop[1] = 0;
    crop[2] = crop[3] = 1;
    if (!finite(at) || !width || !height || !layerW || !layerH || !(tw > 0) || !(th > 0) || !(tanRight - tanLeft > .1f) ||
        !(tanUp - tanDown > .1f) || r.x1 <= r.x0 || r.y1 <= r.y0 || r.x1 > layerW || r.y1 > layerH)
        return false;
    const float cx = vp[0] * at.x + vp[1] * at.y + vp[2] * at.z + vp[3];
    const float cy = vp[4] * at.x + vp[5] * at.y + vp[6] * at.z + vp[7];
    const float cw = vp[12] * at.x + vp[13] * at.y + vp[14] * at.z + vp[15];
    if (!std::isfinite(cx) || !std::isfinite(cy) || !(cw > .05f))
        return false;
    const float w = static_cast<float>(width), h = static_cast<float>(height);
    const float px = (cx / cw + 1.f) * .5f * w, py = (1.f - cy / cw) * .5f * h;
    const float halfX = tw * .5f / (tanRight - tanLeft) * w, halfY = th * .5f / (tanUp - tanDown) * h;
    const float x0 = px - halfX, x1 = px + halfX, y0 = py - halfY, y1 = py + halfY;
    if (!(x1 > 0) || !(y1 > 0) || !(x0 < w) || !(y0 < h))
        return false;
    const float cx0 = std::clamp(x0, 0.f, w), cy0 = std::clamp(y0, 0.f, h);
    const float cx1 = std::clamp(x1, 0.f, w), cy1 = std::clamp(y1, 0.f, h);
    if (cx1 - cx0 < 8.f || cy1 - cy0 < 8.f)
        return false;
    const float u0 = static_cast<float>(r.x0) / layerW, u1 = static_cast<float>(r.x1) / layerW;
    const float v0 = static_cast<float>(r.y0) / layerH, v1 = static_cast<float>(r.y1) / layerH;
    crop[0] = u0 + (cx0 - x0) / (x1 - x0) * (u1 - u0);
    crop[2] = u0 + (cx1 - x0) / (x1 - x0) * (u1 - u0);
    crop[1] = v0 + (cy0 - y0) / (y1 - y0) * (v1 - v0);
    crop[3] = v0 + (cy1 - y0) / (y1 - y0) * (v1 - v0);
    rect[0] = cx0;
    rect[1] = cy0;
    rect[2] = cx1;
    rect[3] = cy1;
    return crop[2] > crop[0] && crop[3] > crop[1];
}
inline const char* candidateName(uint32_t c) {
    static const char* names[candidates] = {"game+0", "game+1", "game+2", "game+3",
                                            "head+0", "head+1", "head+2", "head+3"};
    return c < candidates ? names[c] : "none";
}

// The game's process (stereo_probe.cpp): a shared microsecond clock, each frame's cameras, and the sample of the
// lag-th newest frame submitted at or before 'us'. Not used by the standalone tests.
uint64_t nowUs();
void noteCameras(const CameraSample& sample);
bool cameraAt(uint64_t us, uint32_t lag, CameraSample& out);
} // namespace spidy::hud084
