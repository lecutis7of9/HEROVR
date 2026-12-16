"""HERO VR 0.0.84 HUD FIX (TEST): the settings, the wiring, the live.txt fallback and the test build's tag."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import live_settings as L  # noqa: E402


def src(path):
    return (ROOT / path).read_text(encoding='utf-8', errors='replace')


class HudFix084(unittest.TestCase):
    def test_settings(self):
        self.assertEqual(L.CHOICE_NAMES['hud_fix'], ('on', 'off'))
        self.assertEqual(L.CHOICE_NAMES['hud_source'], ('auto', 'game', 'head'))
        self.assertEqual(L.SETTINGS['hud_fix'][1], 'SpidyHudFix')
        self.assertEqual(L.SETTINGS['hud_source'][1], 'SpidyHudSource')
        self.assertEqual(L.SETTINGS['hud_frame_size'], ((60, 150), 'SpidyHudFrameSize', L.SETTINGS['hud_frame_size'][2]))
        self.assertEqual(L.parse('hud_fix = off\nhud_source = game\nhud_frame_size = 120\n')[0],
                         {'hud_fix': 'off', 'hud_source': 'game', 'hud_frame_size': 120})
        self.assertEqual(L.export_value('hud_fix', 'off'), 1)
        self.assertEqual(L.export_value('hud_source', 'head'), 2)
        self.assertTrue(L.parse('hud_frame_size = 400\n')[1])
        self.assertIn('hud_fix', L.PERSISTED)  # 0.0.85: the wrist row HUD FIX writes it back
        for key in ('hud_source', 'hud_frame_size'):
            self.assertIn(key, L.START_ONLY)
        for key in ('hud_fix', 'hud_source', 'hud_frame_size'):
            self.assertTrue(L.SETTINGS[key][2].endswith('- live, no restart needed'))
        g = src('src/game_xr.cpp')
        self.assertIn('SpidyHudFix(void* v) { return setLive(v, 0, 1, 5841, hudFixNow', g)
        self.assertIn('SpidyHudSource(void* v) { return setLive(v, 0, 2, 5842, hudSourceNow', g)
        self.assertIn('setLive(v, hud084::sizeLow, hud084::sizeHigh, 5843, hudSizeNow', g)
        self.assertIn('hudFixNow{hud084::fixDefault}', g)  # 0.0.85: off by default
        self.assertIn('inline constexpr uint32_t fixDefault = fixOff;', src('include/spidy/hud084.hpp'))
        for n in ('5841', '5842', '5843'):
            self.assertEqual(len(re.findall(r'\b%s\b' % n, g)), 1)

    def test_fallback_is_083_cards(self):
        g = src('src/game_xr.cpp')
        i = g.index('if (hudFixNow.load() != hud084::fixOn) {')
        j = g.index('} else {', i)
        old = g[i:j]
        self.assertIn('prompt_layer::regions(layerGrid, pieces)', old)
        self.assertIn('prompt_layer::cardRect(', old)
        self.assertNotIn('hud084::', old.replace('hud084::fixOn', ''))

    def test_wiring(self):
        g = src('src/game_xr.cpp')
        self.assertIn('hud084::cameraAt(layerGrid.captureUs, hud084::lagOf(c), sample)', g)  # the pixels' own frame
        self.assertIn('hf.calib.choose(hudSourceNow.load())', g)
        self.assertIn('hud084::cropShift(newest.cam[hyp], slot.world, slot.box, du, dv)', g)
        self.assertIn('hud084::hudPoint(headNow, b.cu(), b.cv(), aspect, size)', g)
        self.assertIn('overlayViews[eye].viewProjection, at, tw, th, crop, W, H', g)
        self.assertIn('HERO VR 0.0.85 HUD FIX: hud_fix %s', g)
        self.assertNotIn('native_hud::Follow anchorFollow', g)  # no 82.1 lazy panel
        p = src('src/stereo_probe.cpp')
        self.assertIn('sample.cam[0] = hud084::makeCamera(stock.pose(), &stock.values[0x400 / 4]);', p)
        self.assertIn('sample.cam[1] = hud084::makeCamera(aligned.pose(), &aligned.values[0x400 / 4]);', p)
        n = src('src/native_eye_gpu.cpp')
        self.assertIn('layerGrid.captureUs = r.sourceUs;', n)
        self.assertIn('mask->sourceUs = copiedUs;', n)
        self.assertIn('grid.stamp = layerGridMs;', n)

    def test_no_new_gpu_work_and_only_game_pixels(self):
        h = src('include/spidy/hud084.hpp')
        self.assertIn('Only the game\'s own UI pixels', h)
        n = src('src/native_eye_gpu.cpp')
        cap = n[n.index('void captureLayer('):n.index('void promptLayerStep(')]
        self.assertEqual(cap.count('CopyResource('), 1)  # the same one colour copy as 0.0.83
        self.assertEqual(cap.count('CopyTextureRegion('), 1)  # the same one alpha read-back

    def test_tag(self):
        c = src('CMakeLists.txt')
        self.assertIn('set(HERO_TEST_VERSION "0.0.85"', c)
        self.assertIn('set(HERO_TEST_NUMBER "1"', c)
        self.assertIn('add_test(NAME hud084 COMMAND spidy_hud084_tests)', c)
        w = src('.github/workflows/hud-084-test.yml')
        self.assertIn('- experiment/084-hud', w)
        self.assertIn('HERO VR 0.0.84 HUD TEST 1 (commit', w)
        self.assertIn('hud084_tests', w)
        self.assertNotIn('gh release create', w)
        self.assertIn('0.0.84 HUD TEST 1', src('docs/084-HUD-FIX-TEST.md'))


if __name__ == '__main__':
    unittest.main()
