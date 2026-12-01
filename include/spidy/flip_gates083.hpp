#pragma once
// HERO VR 0.0.83 FLIP GATES (test): pure rules for when the arms' swing may add to a REALISTIC FLIP.
// - FLIGHT: 0.0.76 took every arm swing away from the flips while flying (the arms steer the flight), which made FLY FLIPS a
//   no-op. Now, with REALISTIC FLIPS on, a FAST swing (hand speed over flightHandThreshold, 2.5 m/s relative to the head, well
//   above the slow arm poses that steer) adds to the flip, scaled by flightHandScale so the view turns gently. Steering reads the
//   arm's position (a slow pose), never its speed, so it is unaffected.
// - COMBAT: with an enemy within combatFlipMetres (15 m) the arms add nothing (a fight means big arm movement for punches and
//   webs); the left stick's flips stay. Out of combat: unchanged.
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace spidy::flip_gates {
inline constexpr float combatFlipMetres = 15.f;
inline constexpr int flightHandThreshold = 250; // cm/s of hand speed against the head
inline constexpr float flightHandScale = .6f;
inline bool inCombat(uint32_t enemyCount, float nearestMetres) {
    return enemyCount != 0 && std::isfinite(nearestMetres) && nearestMetres <= combatFlipMetres;
}
// The hand-speed threshold the arms' flip momentum uses: the player's own, or the flight's higher one while flying.
inline int handThreshold(int base, bool flying) { return flying ? std::max(base, flightHandThreshold) : base; }
// Whether the arms may add to a flip now.
inline bool armsMayFlip(bool handFlipsOn, bool combat) { return handFlipsOn && !combat; }
} // namespace spidy::flip_gates
