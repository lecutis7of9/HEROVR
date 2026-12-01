"""79.10 Prowler stash L1+R1 pull card and WEB LINE MARKER toggle."""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import live_settings as L  # noqa: E402


def src(path):
    return (ROOT / path).read_text(encoding='utf-8', errors='replace')


class StashPull(unittest.TestCase):
    def test_cine_approach_is_lbrb_pull(self):
        d = src('include/spidy/story077d.hpp')
        self.assertIn(
            '{".?AVCineApproachPrompt@@", "LB+RB", "HOLD RIGHT STICK CLICK / TWO-HAND YANK", object, 0, 10}',
            d)
        self.assertNotIn(
            '{".?AVCineApproachPrompt@@", "Y", "PRESS Y (THE SCENE ASKS)", cine, 0, 4}',
            d)
        self.assertIn(
            '{".?AVCineQTEBeginAction@@", "Y", "PRESS Y (THE SCENE ASKS)", cine, 0, 4}',
            d)
        self.assertIn('".?AVCineApproachPrompt@@"', d.split('interactKind')[1].split('catchAllKind')[0])


class WeblineMarker(unittest.TestCase):
    def test_setting(self):
        self.assertEqual(L.CHOICE_NAMES['webline_marker'], ('on', 'off'))
        self.assertEqual(L.SETTINGS['webline_marker'][0], (0, 1))
        self.assertEqual(L.SETTINGS['webline_marker'][1], 'SpidyWeblineMarkerMode')
        self.assertIn('webline_marker', L.PERSISTED)
        self.assertEqual(L.CONTROL_KEYS[24], 'webline_marker')
        self.assertEqual(L.SELECTOR['webline_marker'], 10)
        self.assertEqual(L.parse('webline_marker = off\n')[0]['webline_marker'], 'off')
        self.assertEqual(L.export_value('webline_marker', 'on'), 0)
        self.assertEqual(L.export_value('webline_marker', 'off'), 1)
        self.assertEqual(L.decode_hud_settings(10, L.MARKER)['webline_marker'], 'on')
        self.assertEqual(L.decode_hud_settings(10, L.MARKER | 1 << 6)['webline_marker'], 'off')

    def test_wiring(self):
        h = src('include/spidy/wrist_hud.hpp')
        self.assertIn('weblineMarker, // 79.10 WEB LINE MARKER', h)
        self.assertIn('Control::swingKick) == controls - 1', h)
        self.assertIn('controls = 256', h)
        w = src('src/wrist_hud.cpp')
        self.assertIn('C::gameWallAnims, C::weblineMarker, C::weblineGesture, C::weblineMode, C::slingshot, C::swingKick, C::combatCalibLook', w)
        self.assertIn('r.weblineMarker = true;', w)
        self.assertIn('return "WEB LINE MARKER";', w)
        g = src('src/game_xr.cpp')
        self.assertIn('std::atomic<uint32_t> weblineMarkerNow{0};', g)
        self.assertIn(
            'WINAPI SpidyWeblineMarkerMode(void* v) { return setLive(v, 0, 1, 5662, weblineMarkerNow, asU32); }',
            g)
        self.assertIn('(weblineMarkerNow.load() ? 1u : 0u) << 6', g)
        self.assertIn('if (weblineMarkerNow.load() != 0)', g)
        self.assertIn('continue; // 79.10: live.txt webline_marker', g)

    def test_weblines_toggle(self):  # 0.0.81 hotfix
        self.assertEqual(L.CONTROL_KEYS[25], 'webline_gesture')
        self.assertIn('webline_gesture', L.PERSISTED)
        self.assertEqual(L.SELECTOR['webline_gesture'], 10)
        self.assertEqual(L.decode_hud_settings(10, L.MARKER)['webline_gesture'], 'on')
        self.assertEqual(L.decode_hud_settings(10, L.MARKER | 1 << 7)['webline_gesture'], 'off')
        self.assertEqual(L.decode_hud_settings(3, L.MARKER | 1 << 25), {'webline_gesture': True})
        self.assertEqual(L.parse('webline_gesture = off\n')[0]['webline_gesture'], 'off')
        w = src('src/wrist_hud.cpp')
        self.assertIn('return "WEBLINES";', w)
        self.assertIn('r.weblineGesture = true;', w)
        g = src('src/game_xr.cpp')
        self.assertIn('if (result.weblineGesture)', g)
        self.assertIn('1u << 25', g)
        self.assertIn('(weblineGestureNow.load() == webline_native::modeOff ? 1u : 0u) << 7', g)

    def test_tag(self):
        c = src('CMakeLists.txt')
        self.assertIn('set(HERO_TEST_VERSION "0.0.83"', c)
        self.assertIn('set(HERO_TEST_NUMBER "1"', c)
        self.assertIn('HERO VR 79.10 TEST (commit', src('.github/workflows/dynamic-body-0791.yml'))
        self.assertIn('HERO VR 79.10 TEST (includes 79.9)', src('src/game_xr.cpp'))
        self.assertIn('0.0.79.10 TEST 10', src('docs/0791-WEB-MECHANICS-TEST.md'))


class WeblineModes(unittest.TestCase):  # 0.0.82 experimental test
    def test_settings(self):
        self.assertEqual(L.CHOICE_NAMES['webline_mode'], ('grip', 'wrists', 'twohand'))
        self.assertEqual(L.SETTINGS['webline_mode'][0], (0, 2))
        self.assertEqual(L.SETTINGS['webline_mode'][1], 'SpidyWeblineMode')
        self.assertEqual(L.SETTINGS['webline_hold_ms'][0], (150, 2000))
        self.assertEqual(L.SETTINGS['webline_hold_ms'][1], 'SpidyWeblineHoldMs')
        self.assertIn('webline_mode', L.PERSISTED)
        self.assertIn('webline_hold_ms', L.START_ONLY)
        self.assertEqual(L.CONTROL_KEYS[26], 'webline_mode')
        self.assertEqual(L.SELECTOR['webline_mode'], 10)
        self.assertEqual(L.parse('webline_mode = wrists\nwebline_hold_ms = 600\n')[0]['webline_mode'], 'wrists')
        self.assertEqual(L.export_value('webline_mode', 'twohand'), 2)
        for code, word in ((0, 'grip'), (1, 'wrists'), (2, 'twohand'), (3, 'twohand')):
            self.assertEqual(L.decode_hud_settings(10, L.MARKER | code << 8)['webline_mode'], word)
        self.assertEqual(L.decode_hud_settings(3, L.MARKER | 1 << 26), {'webline_mode': True})

    def test_wiring(self):
        h = src('include/spidy/wrist_hud.hpp')
        self.assertIn('Control::swingKick) == controls - 1', h)
        self.assertIn('controls = 256', h)
        w = src('src/wrist_hud.cpp')
        self.assertIn('return "WEBLINE MODE";', w)
        self.assertIn('C::weblineGesture, C::weblineMode, C::slingshot, C::swingKick, C::combatCalibLook', w)
        g = src('src/game_xr.cpp')
        self.assertIn('WINAPI SpidyWeblineMode(void* v) { return setLive(v, 0, 2, 5692, weblineModeNow, asU32); }', g)
        self.assertIn('SpidyWeblineHoldMs', g)
        self.assertIn('wlMode != webline_modes::modeWrists; // 0.0.82', g)
        self.assertIn('webline_modes::effectiveMode(weblineModeNow.load()) << 8', g)  # 0.0.82 public: WRISTS retired
        self.assertIn('webline_modes::nextMode(weblineModeNow.load())', g)
        self.assertIn('std::atomic<uint32_t> weblineGestureNow{spidy::webline_native::modeOff};', g)  # OFF by default
        self.assertIn('1u << 25 | 1u << 26', g)
        self.assertIn('appendWeblineProgress', g)
        self.assertIn('HERO VR 0.0.82: WEBLINES are OFF by default', g)
        self.assertNotIn('view.weblineMode == 1 ? "WRISTS"', w)
        self.assertIn('webline_modes_tests', src('.github/workflows/webline-modes-082-test.yml'))



class Release082(unittest.TestCase):  # 0.0.82: WEBLINES off by default, DIVE FIX, SWING ASSIST
    def test_weblines_off_once(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / 'live.txt'
            path.write_text('webline_gesture = on\nwebline_mode = wrists\n', encoding='utf-8')
            self.assertIn('webline_gesture on set once to off', L.migrate_082_weblines(path))
            values = L.parse(path.read_text(encoding='utf-8'))[0]
            self.assertEqual((values['webline_gesture'], values['webline_mode']), ('off', 'grip'))
            self.assertIsNone(L.migrate_082_weblines(path))  # once
            path.write_text(path.read_text(encoding='utf-8').replace('webline_gesture = off', 'webline_gesture = on'), encoding='utf-8')
            self.assertIsNone(L.migrate_082_weblines(path))  # a value chosen after the marker stays
            self.assertEqual(L.parse(path.read_text(encoding='utf-8'))[0]['webline_gesture'], 'on')
        self.assertIn(L.MIGRATED_082_WEBLINES, L.HEADER)
        self.assertIn('migrate_082_weblines', src('tools/run_game_vr.py'))

    def test_swing_assist_settings(self):
        self.assertEqual(L.SETTINGS['swing_anchor_range'][:2], ((20, 250), 'SpidySwingAnchorRange'))
        self.assertEqual(L.SETTINGS['swing_assist'][:2], ((0, 1), 'SpidySwingAssist'))
        self.assertEqual(L.SETTINGS['swing_assist_deg'][:2], ((0, 30), 'SpidySwingAssistDeg'))
        self.assertEqual(L.export_value('swing_assist', 'off'), 1)
        for key in ('swing_anchor_range', 'swing_assist', 'swing_assist_deg'):
            self.assertIn(key, L.START_ONLY)
        g = src('src/game_xr.cpp')
        self.assertIn('WINAPI SpidySwingAnchorRange(void* v) { return setLive(v, 20, 250, 5694, swingAnchorRangeNow, asU32); }', g)
        self.assertIn('s.assist = swingAssistNow.load() == 0 ? 1u : 0u;', g)
        b = src('src/game_swing.cpp')
        self.assertIn('solver.setAssist(s.assist ? s.assistDegrees : 0.f);', b)
        self.assertIn('webPress);', b)
        self.assertIn('shot(h.aim, from, world, true)', src('src/swing.cpp'))
        self.assertIn('swingState.owned || diveUp ? Vec3{0, 1, 0} : heroUp', g)


if __name__ == '__main__':
    unittest.main()
