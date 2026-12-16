"""HERO VR 0.0.85 WINDOWS (TEST): the settings, the wiring (one distance for all three views) and the build tag."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import live_settings as L  # noqa: E402


def src(path):
    return (ROOT / path).read_text(encoding='utf-8', errors='replace')


class Windows085(unittest.TestCase):
    def test_settings(self):
        self.assertEqual(L.CHOICE_NAMES['window_fix'], ('on', 'off'))
        self.assertEqual(L.SETTINGS['window_fix'][1], 'SpidyWindowFix')
        self.assertEqual(L.SETTINGS['window_reach'][:2], ((100, 400), 'SpidyWindowReach'))
        self.assertEqual(L.parse('window_fix = off\nwindow_reach = 300\n')[0], {'window_fix': 'off', 'window_reach': 300})
        self.assertEqual(L.export_value('window_fix', 'off'), 1)
        self.assertEqual(L.export_value('window_fix', 'on'), 0)
        self.assertTrue(L.parse('window_reach = 900\n')[1])
        self.assertIn('window_fix', L.PERSISTED)  # 0.0.85: the wrist row WINDOW FIX writes it back
        self.assertIn('window_reach', L.START_ONLY)
        for key in ('window_fix', 'window_reach'):
            self.assertTrue(L.SETTINGS[key][2].endswith('- live, no restart needed'))

    def test_wiring(self):
        p = src('src/stereo_probe.cpp')
        self.assertIn('fix{spidy::window_fix085::fixDefault}, percent{spidy::window_fix085::reachDefault}', p)  # 0.0.85: off, 200 %
        self.assertIn('inline constexpr uint32_t fixDefault = fixOff;', src('include/spidy/window_fix085.hpp'))
        q = p[p.index('void* impostorQueries(void* view, void* cull) {'):]
        q = q[:q.index('\n}\n')]
        self.assertIn('if (windowFix(view, result))', q)
        f = p[p.index('bool windowFix(void* view, void* result) {'):p.index('bool hqSwitch(void* impostor')]
        self.assertIn('farWindowsReady', f)  # the query's prologue and both +88 stores byte-checked
        self.assertIn("wf085::fix.load(std::memory_order_relaxed) != w::fixOn", f)
        self.assertIn('writeFloat(reinterpret_cast<uintptr_t>(result) + 0x88, ours)', f)
        self.assertIn('if (slot < 0) {', f)  # other views (probes, shadows) never written
        h = p[p.index('bool hqSwitch(void* impostor'):p.index('void* impostorQueries(void* view')]
        self.assertNotIn('writeFloat', h)  # read-only
        self.assertNotIn('writeByte', h)
        self.assertIn('entry(w::hqSwitchRva, w::hqSwitchBytes, sizeof(w::hqSwitchBytes))', p)
        self.assertIn('worldFillHook, hqSwitchHook}) {', p)  # disabled on stop
        self.assertIn('constexpr bool farWindowsCandidateWrite = false;', p)  # the eyes-only write stays off
        self.assertEqual(p.count("return 4851;"), 1)
        self.assertEqual(p.count("return 4852;"), 1)
        g = src('src/game_xr.cpp')
        self.assertIn('HERO VR 0.0.85 WINDOWS: window_fix %s, window_reach %u%%', g)
        self.assertIn('windowNow - windowLogAt >= 10000', g)

    def test_tag(self):
        c = src('CMakeLists.txt')
        self.assertIn('set(HERO_TEST_VERSION "0.0.85"', c)
        self.assertIn('set(HERO_TEST_NUMBER "1"', c)
        self.assertIn('add_test(NAME window_fix085 COMMAND spidy_window_fix085_tests)', c)
        w = src('.github/workflows/windows-085-test.yml')
        self.assertIn('- experiment/085-windows', w)
        self.assertIn('HERO VR 0.0.85 WINDOWS TEST 1 (commit', w)
        self.assertIn('name: herovr-85-windows-test', w)
        self.assertIn('window_fix085_tests', w)
        self.assertNotIn('gh release create', w)
        self.assertIn('0.0.85 WINDOWS TEST 1', src('docs/085-WINDOWS-TEST.md'))


if __name__ == '__main__':
    unittest.main()
