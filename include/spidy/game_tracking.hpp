#pragma once
#include "combat38.hpp"
#include "head_clearance.hpp"
#include "native_rays.hpp"
#include "native_view.hpp"
#include "realistic_flip.hpp"
#include "swing.hpp"
#include "tracking.hpp"
#include "wall_roll.hpp"
#include <algorithm>
#include <cmath>
#include <limits>

namespace spidy {
// triggerWebs: the controllers' triggers are the hands' web buttons (Input's
// grip) and their grips the reels (Input's trigger), swapped from the default.
Input trackedSwingInput(const XrFrame& frame, const Rig& rig, bool triggerWebs = false);
native_rays::Command controllerAimRays(const Input&, uint64_t serial);
struct GameMotionFrame {
    bool active{}, releaseWebs = true;
    // Why the frame could not be placed (GameTrackingRig::Inactive bits;
    // zero while active).
    uint32_t inactive{};
    std::int64_t predictedDisplayTime{};
    Input swing{};
    Mat4 head{};
    std::array<Mat4, 2> eyes{};
    std::array<Pose, 2> hands{};
    // The headset and the controllers' OpenXR grip poses, in the world: the
    // player's body follows them (native_body). A hand's grip keeps the
    // identity orientation while it is not tracked.
    Pose headPose{};
    std::array<Pose, 2> grips{};
    std::array<EyeFov, 2> fovs{};
    uint32_t nativeKeys{};
    // The left stick in the stock camera's horizontal axes, -1..1: native
    // walking on the virtual Xbox controller, where nativeKeys has W/A/S/D.
    float walkRight{}, walkForward{};
    // The axes those two were measured along, in the world. The game camera's
    // forward and right, level - or laid into the surface, while the game's
    // own crawl holds the player on one and the view has turned onto it.
    Vec3 walkForwardAxis{}, walkRightAxis{};
    Vec3 anchor{}; // Player feet that placed this frame's head, eyes, and hands.
    // How far the head was brought down to keep it under the surface over the
    // player, metres (zero where nothing is over him).
    float headDrop{};
    // How far the head, eyes and hands stand off the wall or ceiling the game
    // holds the player on (zero while it stands), and the head's height over
    // that surface as placed from the feet, before and after (while onSurface).
    Vec3 standOff{};
    bool onSurface{};
    float surfaceHeight{}, surfaceClearance{};
    // The player stands on the surface that holds them (SurfaceHold): the
    // tracking space turns onto it; and how far it leans from the world's up
    // now, radians (0 level, a quarter turn on a wall).
    bool standing{};
    float wallRoll{};
    bool wallRotate{};
    float flyRoll{}; // Update 38.5: FLY ROLL's angle applied this frame (radians)
    // 0.0.76 roll fix: that roll as the world turn about the head (identity: none). The body drawn from `anchor`
    // turns with it about the head (fly076::RollFrame::aboutHead), so it stays under the head as the view rolls.
    Quat flyRollTurn{};
    // 0.0.76 LEVEL VIEW (fly076::levelView, FLY ROLL COMFORT): the view stayed level and only the body takes
    // flyRollTurn (its up and its feet about the head); false: the view rolled with it (FULL).
    bool flyRollBodyOnly{};
    float flyLookUp{}; // 0.0.74 test 10: FLY LOOK UP's pan applied this frame (0 none .. 1 the full pitch up)
    float viewTilt{};
    // 79.7: the yaw the safety put back this frame, degrees (0: none).
    float yawJumpDegrees{};
    // 79.7: the game's crawl in the level view: the wall's outward normal (zero: none) and the placed head's
    // distance from its plane, metres.
    Vec3 crawlNormal{};
    float crawlHeadDistance{};
    // For the player's body: the up the view stands him along (the world's
    // until it turns onto a surface), the point of that surface under his
    // feet, from the feet (zero on the ground), and a flip's tilt alone, in
    // the tracking space's axes as swing.tilt is (swing.tilt also carries
    // the surface's turn).
    Vec3 standUp{0, 1, 0}, floor{};
    Quat flipTilt{};
    // How far the eyes, and the hands and the body placed with them, moved
    // out of what the world is built of (HeadClearance), metres in the world.
    Vec3 headPush{};
    Quat bodyTilt() const {
        return standing ? flipTilt : swing.tilt;
    }
    std::int64_t locatedTime{}; // 0.0.76 JITTER FIX: when XrFrame::eyes were located (POSE CHECK reads it)
};
// The wall or ceiling that holds the player, as the swing module reports it
// (game_swing::Data's wall): the swing's own wall, or the game's wall crawl.
//
// Both of them, since October 14. The crawl was held back while how it takes
// the stick went unmeasured, and that left the one state whose own interacts
// work on a wall - the crawl, the only one the game calls supported there -
// looking nothing like the wall walking the player asked to keep ("i like how
// it feel to walk on building and stand on their side"), so a vent cost him
// the view. The stick's own axes are laid into the surface for it below, and
// CrawlStick (crawl_stick.hpp) measures what the game does with them.
struct SurfaceHold {
    Vec3 normal{}; // out of the surface, unit; zero: none holds the player
    Vec3 anchor{}; // the point of it under the player's body, in the world
    float speed{}; // the player's speed, m/s
    bool crawl{};  // the game's wall crawl: its actor's feet are on the surface
};
// The native collision capsule's centre is clear even when a projecting
// pillar covers the point half a metre off the facade used by the crawl.
inline Vec3 headCollisionOrigin(Vec3 feet, Vec3 bodyUp, const SurfaceHold& surface, bool physicalClimb) {
    const Vec3 n = normalized(surface.normal);
    const bool holds = finite(n) && length(n) > .5f && finite(surface.anchor);
    if (holds && !(physicalClimb && std::abs(n.y) < .5f))
        return surface.anchor + n * .5f;
    return feet + (finite(bodyUp) && length(bodyUp) > .5f ? normalized(bodyUp) : Vec3{0, 1, 0});
}
// Standing on a wall (the STAND ON WALLS setting). Once the player walks the
// surface that holds them (the left stick tilted, slower than wallStrideSpeed:
// the swing's walk is 6 m/s), or has come to rest on it (slower than
// wallStandSpeed; in the game's crawl at once), the tracking space turns so
// that the surface is its floor: up along the surface's normal, the floor
// under the player's body on the surface, a quarter turn in 0.15 s
// (wallTurnRate, radians a second). Players asked for it near instant:
// looking up a wall they stick to strains the neck, and a slow turn of the
// world is the uncomfortable kind. It stays so on the wall, round its
// corners included, until the surface lets go; then it turns back level as
// fast, and keeps the heading it has. A run along a wall never turns it.
// At rest only, a player who walked up a wall kept the upright view until
// they let go of the stick (October 10 headset report).
constexpr float wallStandSpeed = 1.5f, wallStrideSpeed = 7.5f, wallTurnRate = 10.5f;
// The game sticks the player to walls and ceilings (its wall crawl): the
// feet on the surface, the actor's up along its normal. A head placed upright
// from those feet is on the wall, or inside it. It stands off the surface
// instead: wallClearance once the actor has turned onto it, then never closer
// than minWallClearance; a head moved back stays where it went.
constexpr float wallClearance = .5f, minWallClearance = .25f;
// 79.7: the game's own crawl, level view: the head's stand-off from the wall, and the
// most a frame may turn the tracking space's yaw on a wall without the right stick.
constexpr float gameCrawlStandOff = .3f, yawJumpLimit = 1.0471976f;
// The head never goes through what is over the player. A ray from his feet
// along the surface he stands on says how far there is, and the head stops
// headClearance short of that, never closer to the feet than leastHeadroom -
// a crouch, which is what a duct is. Inside the first mission's vent the head
// stood at the player's own eye height over its floor and so out through its
// roof (the player, October 14: "the camera clips through the top of it when
// inside"). Measured along the surface's own normal, so it is one rule on a
// wall, on a ceiling and on the ground; `headroomReach` is as far as the ray
// bothers to look, past which nothing is over him that matters.
constexpr float headClearance = .2f, leastHeadroom = .5f, headroomReach = 3.f;
// The game's crawl on a floor is a vent or a duct: the game will not stand
// the hero up there, so neither does the view. Once it has crawled him on the
// floor for crawlSettleSeconds (its crawl turning him over a wall's top onto
// a roof stands him up within 0.3 s) the head goes no higher than a crouch,
// crawlRoom less headClearance over the floor, whatever a ray finds over it:
// part of the first mission's duct has no roof the rays can hit, and the head
// stood out through it at the player's own eye height (October 14, 19:57).
constexpr float crawlRoom = 1.2f, crawlSettleSeconds = .4f;
// On the game's crawl the stick goes along the game camera's own look laid
// onto the surface; where less than crawlLook of that look lies along the
// surface (the camera faces it), along the camera's up laid onto it instead.
constexpr float crawlLook = .2f;
// A break in play this short keeps the view standing where it stood
// (GameTrackingRig::update); a floor that moves under a player the view has
// turned onto it follows him in surfaceGlideSeconds (63%).
constexpr float blipSeconds = .5f, surfaceGlideSeconds = .05f;
// A surface: the actor's up more than 45 degrees from the world's; standing
// again within 35 degrees.
constexpr float surfaceEnterCos = .7071068f, surfaceLeaveCos = .819152f;
// The stand-off approaches its target by 63% in standOffSeconds; the first
// surfaceSettleSeconds on a surface are the actor turning onto it.
constexpr float standOffSeconds = .06f, surfaceSettleSeconds = .5f;
// A flip: in the air the left stick turns the player head over heels, the
// tracking space tilting about the head (the eyes stay where they are): ahead
// pitches forward (a front flip), back a backflip, to a side a cartwheel, as
// fast as the stick is tilted. Let go, the player turns back level the short
// way; pushed again on the way, the stick takes the turn over where it is. A
// stick held into the air (a running jump) moves the player until it is let
// go once there. A held in the air flips with the stick at once, held or not
// from the ground, and keeps the angle while the stick rests; let go of A
// and the stick, the player turns back level. A tap (let go within
// tapSeconds) is one whole flip the way the stick points, ahead with it at
// rest; pressed again during it, A takes the flip over where it is. Landing,
// or the game holding the player on a wall or a ceiling, brings it back level
// quickly. A press that starts on the ground, a wall or a perch is the game's
// jump (AirJumpFilter), never a flip.
class FlipMotion {
  public:
    // Held, the stick turns the player a whole turn in holdTurnSeconds at
    // full tilt (past stickDeadZone, full from stickFull, as smooth turning
    // does), the turn reaching 63% of what the stick asks in spinUpSeconds. A
    // tap's flip takes tapTurnSeconds a turn; let go, the player turns back
    // level at a turn in returnTurnSeconds, from a landing twice as fast. Over
    // the last easeAngle radians to level it slows, to no less than `slowest`.
    // On the ground, a wall or a ceiling for landingSeconds: landed. speed()
    // makes all three turns as much faster or slower.
    static constexpr float holdTurnSeconds = 1.5f, tapTurnSeconds = 1, returnTurnSeconds = 1, tapSeconds = .25f,
                           spinUpSeconds = .08f, stickDeadZone = .2f, stickFull = .9f, easeAngle = .4f,
                           slowest = .3f, landingSeconds = .08f;
    struct Sample {
        bool jump{};              // A is held
        bool airborne{};          // the player is in the air (game_swing::airborne)
        bool surface{};           // the game holds the player on a wall or a ceiling
        float stickX{}, stickY{}; // the left stick
        Quat head{};              // the headset in the tracking space
        float seconds{};          // since the sample before
    };
    // The tracking space's tilt after this sample (the identity: level).
    Quat update(const Sample&);
    Quat tilt() const {
        return tilt_;
    }
    bool level() const {
        return phase_ == Phase::level;
    }
    // The left stick (or A held in the air) turns the flip: the stick moves
    // the player no more.
    bool steering() const {
        return phase_ == Phase::holding;
    }
    // Radians turned since the press, all ways.
    float turned() const {
        return turned_;
    }
    // How fast the stick turns the player at full tilt, radians a second (the
    // FLIP SPEED setting), from a quarter to four times the holdTurnSeconds
    // turn; a tap's flip and the way back level go as much faster or slower.
    // A turn in holdTurnSeconds until set; reset() keeps it.
    void speed(float radiansPerSecond);
    // The stick's turn at full tilt, radians a second (what speed() set):
    // REALISTIC FLIPS steer by it.
    float steeringRate() const {
        return 6.2831853f / holdTurnSeconds * scale_;
    }
    // Level at once (a menu, a recenter, another player). A held A stays held:
    // it flips again only once let go and pressed in the air; a held stick
    // flips again only once let go in the air.
    void reset();

  private:
    enum class Phase { level, holding, flipping, settling };
    // Starts the way back to level: flipping (round the way `way` turns, a
    // whole turn from level) or settling (the short way).
    void toLevel(Phase, Vec3 way = {});
    Phase phase_ = Phase::level;
    Quat tilt_{}, from_{};
    Vec3 spin_{};            // the stick's turn in the tracking space, radians a second
    Vec3 tapWay_{};          // the stick's way during a press (unit; zero: none)
    Vec3 axis_{-1, 0, 0};    // to level: the axis it turns about (unit)
    float total_{}, left_{}; // to level: radians in all, and those still to turn
    // To level, radians a second: a flip's speed before its slowing, the turn
    // now, and settling's.
    float speed_{}, rate_{}, returnRate_{};
    float turned_{}, landed_{}, heldFor_{};
    float scale_ = 1; // speed(): the turns' speed over the constants'
    bool held_{}, fromAir_{};
    // The stick has been at rest in the air since the landing (it flips when
    // pushed), and this hold began with a press of A (let go soon: a tap).
    bool stickFree_{}, tap_{};
};
// Converts one complete predicted tracking sample into world-space head, eyes,
// hand aims, and physical swing input. The game adapter still owns collision and
// movement, and must only submit while its gameplay/lifetime gate is valid.
class GameTrackingRig {
  public:
    // gameForward and gameUp: the game camera's look and its up, as it
    // holds them (its third and second rows). surfaceUp: the up of the
    // player's actor, the world's while it stands. airborne: the player is in
    // the air, so A or the left stick flips now (FlipMotion). surface: the
    // wall or ceiling that holds the player.
    GameMotionFrame update(const XrFrame&, Vec3 playerFeet, Vec3 gameForward, bool gameplay,
                           Vec3 surfaceUp = {0, 1, 0}, bool airborne = false, const SurfaceHold& surface = {},
                           Vec3 gameUp = {0, 1, 0});
    // Why a frame was not placed (GameMotionFrame::inactive).
    enum Inactive : uint32_t {
        notPlaying = 1,     // a menu, a scene, the game's own camera
        unfocused = 2,      // the headset not worn or not focused, or no frame
        noHead = 4,         // the head's pose was not tracked
        noFeet = 8,         // the player's feet were not a place
        noCamera = 16,      // the game camera had no level look before the start
        badFrameTime = 32,  // a frame of no time, or over a tenth of a second
        staleDisplay = 64,  // the headset gave a display time no later than the last
        noEyes = 128,       // an eye's pose or lens was not usable
    };
    // How far a flick of the right stick turns the player (0: it does not);
    // 30 degrees until set. reset() keeps it.
    void snapTurn(float radians) {
        snap_ = std::isfinite(radians) ? std::clamp(radians, 0.f, 3.1415927f) : .5235988f;
    }
    // How fast the right stick turns the player while held over, radians a
    // second at full tilt (slower tilted less); 0 until set: it snap turns
    // instead. reset() keeps it.
    void smoothTurn(float radiansPerSecond) {
        smooth_ = std::isfinite(radiansPerSecond) ? std::clamp(radiansPerSecond, 0.f, 6.2831853f) : 0.f;
    }
    // Version 0.0.73 PUNISHER VAN (van072::Driver): the van's own turn this frame, radians (+: left), turns
    // the tracking space about the head next update (the cab rides in it); `lockStick`: the right stick turns
    // nothing (it would swing the van with the room). Set every frame; reset() clears both.
    void vehicleTurn(float radians, bool lockStick) {
        vehicleTurn_ = std::isfinite(radians) ? std::clamp(radians, -1.f, 1.f) : 0.f;
        stickLocked_ = lockStick;
    }
    // 0.0.74 test 1 SEATED DRIVING (vehicle074::Seat): the tracking space raised `metres` (world up; -.9 .. .6) so
    // a seated player's eye is at the driver seat's; set every frame (0: standing); reset() clears it. The lift
    // used by the last update is seatLiftApplied() (the van's room is moved back by it, game_xr).
    void seatLift(float metres) {
        seatLift_ = Vec3{0, std::isfinite(metres) ? std::clamp(metres, -.9f, .6f) : 0.f, 0};
    }
    float seatLiftApplied() const {
        return seatLiftApplied_.y;
    }
    // 0.0.74 test 10 SEAT CENTRE: the whole offset (world, metres): y as seatLift, the level part at most 1 m
    // (its way kept) - the seated eye centred on the driver seat too. Any NaN: none. Set every frame.
    void seatOffset(Vec3 metres) {
        if (!std::isfinite(metres.x) || !std::isfinite(metres.y) || !std::isfinite(metres.z)) {
            seatLift_ = {};
            return;
        }
        Vec3 o{metres.x, std::clamp(metres.y, -.9f, .6f), metres.z};
        const float n = std::sqrt(o.x * o.x + o.z * o.z);
        if (n > 1.f) { // 0.0.78 SEAT REACH: vehicle074::seatReach (was .5 m)
            o.x *= 1.f / n;
            o.z *= 1.f / n;
        }
        seatLift_ = o;
    }
    Vec3 seatOffsetApplied() const {
        return seatLiftApplied_;
    }
    // Update 38.5 FLY ROLL (extras385::fly::Roll): the view rolled `radians` about the head's level
    // look (+ the right side down), the tracking space tilted the way WALL ROLL tilts it; a mod-side
    // view transform, not the game's camera. `stickRolls`: the right stick rolls, so it turns nothing.
    // Set every frame; reset() keeps it.
    void flyRoll(float radians, bool stickRolls) {
        flyRoll_ = std::isfinite(radians) ? std::clamp(radians, -3.1415927f, 3.1415927f) : 0.f;
        flyStick_ = stickRolls;
    }
    // 0.0.74 test 10 FLY LOOK UP (fly_feel::Pan, pitchUpTilt): the view pitched up `weight` (0..1) of a quarter turn
    // about the body's own right axis toward the body's head direction, the head kept in place; the hands and all
    // the tracking space places turn with it. A mod-side view transform like FLY ROLL (applied before it). Set
    // every frame; reset() keeps it.
    // HERO VR 0.0.76 FLIGHT (fly076::BodyRoll): FLY ROLL's angle about this world axis (the flight's own way)
    // instead of the head's level look; zero: the level look as before. Set every frame; reset() keeps it.
    // 0.0.76 LEVEL VIEW (fly076::levelView): true, the roll turns only the body (Output::flyRollBodyOnly) and the
    // view, the hands and the tracking space stay level with the horizon. Set every frame; reset() keeps it.
    void flyRollLevel(bool level) { flyLevel_ = level; }
    void flyRollAxis(Vec3 worldAxis) {
        flyAxis_ = finite(worldAxis) && length(worldAxis) > .5f ? normalized(worldAxis) : Vec3{};
    }
    // HERO VR 0.0.76 FLIGHT: while it flies, no control of the player's flips the player (A, the left stick, the
    // arms' swing: they are the flight's); `upright` (Y held, the orientation brake) rights the flip as the old
    // A air brake did. Set every frame; reset() keeps it.
    void flyControls(bool flying, bool upright) {
        flyOwns_ = flying;
        flyUpright_ = flying && upright;
    }
    void flyLookUp(float weight) {
        flyLookUp_ = std::isfinite(weight) ? std::clamp(weight, 0.f, 1.f) : 0.f;
    }
    // Whether A and the left stick in the air flip the player (FlipMotion;
    // the experimental FLIPS setting); off until set, when A there does
    // nothing and the stick moves the player. Switched off mid-flip, the
    // player is level at once. reset() keeps it.
    void flips(bool on) {
        flips_ = on;
    }
    // How fast a flip turns the player at full tilt of the left stick,
    // radians a second (FlipMotion::speed; the FLIP SPEED setting). reset()
    // keeps it.
    void flipSpeed(float radiansPerSecond) {
        flip_.speed(radiansPerSecond);
    }
    // Which button webs (the WEB BUTTON setting): off, the grip shoots and
    // holds a hand's web and the trigger reels it in and shoots web balls; on,
    // the trigger webs and the grip reels. The grip until set; reset() keeps
    // it. Menus, fists and the T-pose calibration keep the buttons as they are.
    // A change lets go of both webs, as a long break does: a button held across
    // it does nothing until it is let go.
    void triggerWebs(bool on) {
        buttonsChanged_ |= on != triggerWebs_;
        triggerWebs_ = on;
    }
    // Whether the view turns onto a wall the player stands on (the STAND ON
    // WALLS setting); on until set. Off, it stays upright: beside the swing's
    // wall, stood off the game's crawl. Switched off on a wall, the view turns
    // back level. reset() keeps it.
    // How far it is from the player's feet to the surface over them, along
    // the one he stands on, metres. Zero: nothing is, or nothing was measured,
    // and the head goes where the player's own head is.
    void headroom(float metres) {
        headroom_ = std::isfinite(metres) && metres > 0 ? metres : 0.f;
    }
    void standOnWalls(bool on) {
        standOnWalls_ = on;
    }
    // The eyes out of what the world is built of (HeadClearance). Before an
    // update: a point inside the player's body, where no wall is (the rays'
    // start), and each surface found since the last one - by the rays the
    // last clearanceRays() asked for, and the wall that holds the player
    // (held). Without a body point the eyes go where the headset puts them.
    void bodyCentre(Vec3 at) {
        bodyCentre_ = at;
    }
    void surfaceFound(HeadClearance::Surface s, bool held = false) {
        clearance_.found(s, held);
    }
    // After an update: the rays for the next batch, along the head's own
    // look, side and up.
    std::array<HeadClearance::Ray, HeadClearance::rays> clearanceRays(Vec3 look, Vec3 side, Vec3 up) const {
        const bool closeClimb = handClimb_ && !standing_ && length(climbNormal_) > .5f;
        return clearance_.next(look, side, up, closeClimb ? .75f : 0.f);
    }
    const HeadClearance& clearance() const {
        return clearance_;
    }
    void handClimb(bool on) {
        handClimb_ = on;
        if (!on)
            wallRoll_.reset();
    }
    void wallDistance(float metres) {
        wallDistance_ = std::isfinite(metres) ? std::clamp(metres, HeadClearance::margin, 1.f) : .4f;
    }
    // REALISTIC FLIPS (RealisticFlip), from the VR settings; off, the flips
    // are FlipMotion's. reset() keeps them.
    void automaticFlips(RealisticFlipSettings settings) {
        autoSettings_ = settings;
    }
    // Version 0.0.62 HAND FLIPS (combat38 handFlips): off, the arms' movement adds nothing to a
    // REALISTIC FLIP (B3ARVR: "it's hard to do anything when I'm moving around all of the time");
    // the swing's flight, the stick and A still turn and right the player. On by default (0.0.6).
    void handFlips(bool on) {
        if (!on && handFlips_)
            automaticHands_.reset();
        handFlips_ = on;
    }
    bool handFlipsOn() const { return handFlips_; }
    // HERO VR 0.0.83 COMBAT FLIPS (flip_gates.hpp): in combat (an enemy within 15 m) the arms add nothing to a flip, the left
    // stick's flips stay. Set every frame; reset() keeps it. And FLIGHT FLIPS: how many frames a fast arm swing added to a flip
    // while flying / was held back in combat (the session report's one line).
    void combatNear(bool near) { combatNear_ = near; }
    uint32_t flyArmFlipFrames() const { return flyArmFlipFrames_; }
    uint32_t combatArmBlockFrames() const { return combatArmBlockFrames_; }
    // The swing's flight for the next update: its velocity and its webs' pull.
    void flight(RealisticFlight sample) {
        flight_ = sample;
    }
    // Update 38 WALL TILT (combat38::TiltGuard): 0 SAFE levels the view at a death or a
    // respawn and keeps it within 60 degrees of level while no surface holds the player;
    // 1 OFF, 37.2's. diedOrRespawned() levels it at the next update (SAFE only).
    void wallTilt(uint32_t mode) {
        tiltMode_ = mode;
    }
    // HERO VR 0.0.77 CUT7 WALL VIEW (live.txt wall_view): true (level, game_xr's default) keeps the horizon world-up
    // while a wall or the game's crawl holds the player - the body still crawls, the view is never turned onto the
    // wall (the owner's cut6 video: the view rotated on the wall); false turns it onto the wall, as cut6.
    void wallLevel(bool on) {
        wallLevel_ = on;
    }
    uint32_t yawJumps() const { return yawJumps_; }
    bool wallLevelOn() const {
        return wallLevel_;
    }
    void diedOrRespawned() {
        levelNow_ = true;
    }
    const combat38::TiltGuard& tiltGuard() const {
        return tiltGuard_;
    }
    void reset();

  private:
    uint32_t tiltMode_{};
    bool levelNow_{};
    float safeYaw_{};
    bool safeYawSet_{};
    uint32_t yawJumps_{};
    bool wallLevel_ = false; // CUT7 WALL VIEW (game_xr sets it from live.txt wall_view, level by default)
    combat38::TiltGuard tiltGuard_{};
    RealisticFlipSettings autoSettings_{};
    RealisticFlight flight_{};
    RealisticFlip automatic_{};
    AutomaticHandMotion automaticHands_{};
    bool handFlips_ = true; // Version 0.0.62 HAND FLIPS
    bool combatNear_{};
    uint32_t flyArmFlipFrames_{}, combatArmBlockFrames_{};
    bool automaticStickReady_{}, automaticBrakeHeld_{}, automaticBrakeFromAir_{};
    Rig rig_{};
    FlipMotion flip_{};
    Pose lastHead_{};
    Vec3 lastFeet_{}, standOff_{}, lastGameForward_{0, 0, -1};
    std::int64_t lastTime_{};
    bool initialized_{}, wasActive_{}, turnHeld_{}, pendingRecenter_{}, onSurface_{}, flips_{};
    // The trigger webs, and the web button changed since the last frame of play.
    bool triggerWebs_{}, buttonsChanged_{};
    float snap_ = .5235988f, smooth_{};
    float vehicleTurn_{}; // Version 0.0.73 PUNISHER VAN
    Vec3 seatLift_{}, seatLiftApplied_{}; // 0.0.74 test 1 SEATED DRIVING (test 10: all three axes)
    bool stickLocked_{};
    // The stand-off wanted along the surface's normal, and the time on it.
    float surfaceDepth_{}, surfaceSeconds_{};
    // Standing on a wall: the turn of the level tracking space about the
    // player's feet, in the world's axes, and the way its floor has gone
    // from the feet onto the surface.
    Quat surfaceTurn_{};
    Vec3 surfaceShift_{};
    bool standing_{}, standOnWalls_ = true;
    bool handClimb_{};
    float wallDistance_ = .4f;
    WallRollGesture wallRoll_;
    float flyRoll_{}, flyLookUp_{};
    bool flyStick_{};
    Vec3 flyAxis_{};
    bool flyLevel_{};
    bool flyOwns_{}, flyUpright_{};
    Vec3 climbNormal_{}, runNormal_{}, runAhead_{};
    Quat climbView_{};
    float runYaw_{}, runHeadYaw_{};
    bool wallRunning_{};
    float runIdleSeconds_{};
    float headroom_{};
    Vec3 headDrop_{};
    HeadClearance clearance_{};
    Vec3 bodyCentre_{std::numeric_limits<float>::quiet_NaN(), 0, 0};
};
} // namespace spidy
