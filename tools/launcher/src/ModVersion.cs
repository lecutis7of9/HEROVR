// SM2 VR Launcher - the mod's version. Published versions are semver ("Version 0.0.1", tag v0.0.1); installs made
// before 0.0.1 carry the legacy internal "Update NN.N" in PORT-VERSION and always count as older than any semver.
//   VERSION        "0.0.1"                         (read first)
//   PORT-VERSION   "Version 0.0.1 (build 38.5)"    (semver parsed out; "(build 38.5)" is only a note)
//   PORT-VERSION   "Update 38.5"                   (legacy, old installs)
using System;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;

namespace Sm2VrLauncher
{
    sealed class ModVersion : IComparable<ModVersion>, IEquatable<ModVersion>
    {
        public bool Legacy;
        public int Major, Minor, Patch;
        public string Pre = "";            // semver pre-release ("beta.2"), "" for a release
        public string BuildMeta = "";      // semver "+..." (ignored for ordering)
        public string BuildNote;           // "38.5" from "(build 38.5)"
        public Version LegacyNumber;       // 38.5 for "Update 38.5"
        public string Raw;

        static readonly Regex Sem = new Regex(@"(?<![\d.])v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?![\d.])", RegexOptions.IgnoreCase);
        static readonly Regex BuildRx = new Regex(@"\(\s*build\s+([0-9][0-9A-Za-z.\-]*)\s*\)", RegexOptions.IgnoreCase);
        static readonly Regex LegacyRx = new Regex(@"^\s*(?:update\s+)?v?(\d+(?:\.\d+){0,3})\s*$", RegexOptions.IgnoreCase);

        /// <summary>"0.0.1", "v0.0.1", "Version 0.0.1 (build 38.5)", "0.1.0-beta.2+abc", or legacy "Update 38.5" /
        /// "v38.5" / "38.5". Null when nothing parses.</summary>
        public static ModVersion Parse(string s)
        {
            if (string.IsNullOrWhiteSpace(s)) return null;
            s = s.Trim();
            string note = null;
            var bm = BuildRx.Match(s);
            if (bm.Success) { note = bm.Groups[1].Value; s = s.Remove(bm.Index, bm.Length).Trim(); }
            bool saysUpdate = Regex.IsMatch(s, @"^\s*update\b", RegexOptions.IgnoreCase);
            if (!saysUpdate)
            {
                var m = Sem.Match(s);
                if (m.Success)
                {
                    int a, b, c;
                    if (int.TryParse(m.Groups[1].Value, out a) && int.TryParse(m.Groups[2].Value, out b) && int.TryParse(m.Groups[3].Value, out c))
                        return new ModVersion { Major = a, Minor = b, Patch = c, Pre = m.Groups[4].Value, BuildMeta = m.Groups[5].Value, BuildNote = note, Raw = s };
                }
            }
            var l = LegacyRx.Match(s);
            if (!l.Success) l = Regex.Match(s, @"^\s*update\s+(\d+(?:\.\d+){0,3})", RegexOptions.IgnoreCase);
            if (l.Success)
            {
                string v = l.Groups[1].Value; if (!v.Contains(".")) v += ".0";
                Version r;
                if (Version.TryParse(v, out r)) return new ModVersion { Legacy = true, LegacyNumber = r, BuildNote = note, Raw = s };
            }
            return null;
        }

        /// <summary>The installed version of a mod folder: VERSION first, then PORT-VERSION. Null when neither reads.</summary>
        public static ModVersion Read(string root)
        {
            if (string.IsNullOrEmpty(root)) return null;
            string fromVersion = FirstLine(Path.Combine(root, "VERSION"));
            string fromPort = FirstLine(Path.Combine(root, "PORT-VERSION"));
            ModVersion v = Parse(fromVersion);
            if (v != null && v.Legacy) v = null;            // VERSION is semver-only
            var p = Parse(fromPort);
            if (v == null) return p;
            if (v.BuildNote == null && p != null) v.BuildNote = p.BuildNote;   // keep "(build 38.5)" from PORT-VERSION
            return v;
        }

        /// <summary>The same rule for the first lines of VERSION / PORT-VERSION found inside a zip.</summary>
        public static ModVersion FromFiles(string versionLine, string portVersionLine)
        {
            var v = Parse(versionLine); if (v != null && v.Legacy) v = null;
            var p = Parse(portVersionLine);
            if (v == null) return p;
            if (v.BuildNote == null && p != null) v.BuildNote = p.BuildNote;
            return v;
        }

        public static string FirstLine(string file)
        {
            try
            {
                if (!File.Exists(file)) return null;
                foreach (var l in File.ReadAllLines(file)) { string t = l.Trim().TrimStart(new[] { '\uFEFF' }); if (t.Length > 0) return t; }
            }
            catch { }
            return null;
        }

        /// <summary>"0.0.1" / "0.1.0-beta.2" (semver) or "38.5" (legacy).</summary>
        public string Number
        {
            get { return Legacy ? LegacyNumber.ToString() : Major + "." + Minor + "." + Patch + (Pre.Length > 0 ? "-" + Pre : ""); }
        }
        /// <summary>"Version 0.0.1" or, for an old install, "Update 38.5".</summary>
        public string Display { get { return Legacy ? "Update " + Number : "Version " + Number; } }
        /// <summary>"Version 0.0.1 (build 38.5)".</summary>
        public string DisplayLong { get { return Display + (BuildNote != null && !Legacy ? " (build " + BuildNote + ")" : ""); } }
        public string Tag { get { return "v" + Number; } }
        public override string ToString() { return Display; }

        // ---- Ordering: every legacy version < 0.0.1; semver 2.0.0 precedence otherwise ---------------------

        public int CompareTo(ModVersion o)
        {
            if (ReferenceEquals(o, null)) return 1;
            if (Legacy != o.Legacy) return Legacy ? -1 : 1;
            if (Legacy) return LegacyNumber.CompareTo(o.LegacyNumber);
            int c = Major.CompareTo(o.Major); if (c != 0) return c;
            c = Minor.CompareTo(o.Minor); if (c != 0) return c;
            c = Patch.CompareTo(o.Patch); if (c != 0) return c;
            return ComparePre(Pre, o.Pre);
        }

        static int ComparePre(string a, string b)
        {
            if (a == b) return 0;
            if (a.Length == 0) return 1;        // a release is above its pre-releases
            if (b.Length == 0) return -1;
            var x = a.Split(new[] { '.' }); var y = b.Split(new[] { '.' });
            for (int i = 0; i < Math.Min(x.Length, y.Length); i++)
            {
                bool xn = x[i].All(char.IsDigit), yn = y[i].All(char.IsDigit);
                int c;
                if (xn && yn) { c = x[i].Length != y[i].Length ? x[i].TrimStart(new[] { '0' }).Length.CompareTo(y[i].TrimStart(new[] { '0' }).Length) : 0; if (c == 0) c = string.CompareOrdinal(x[i].TrimStart(new[] { '0' }), y[i].TrimStart(new[] { '0' })); }
                else if (xn) c = -1;            // numeric identifiers sort below alphanumeric ones
                else if (yn) c = 1;
                else c = string.CompareOrdinal(x[i], y[i]);
                if (c != 0) return c;
            }
            return x.Length.CompareTo(y.Length);
        }

        public bool Equals(ModVersion o) { return !ReferenceEquals(o, null) && CompareTo(o) == 0; }
        public override bool Equals(object o) { return Equals(o as ModVersion); }
        public override int GetHashCode() { return Legacy ? LegacyNumber.GetHashCode() : (Major * 1000003 ^ Minor * 1009 ^ Patch ^ Pre.GetHashCode()); }
        public static bool operator >(ModVersion a, ModVersion b) { return !ReferenceEquals(a, null) && a.CompareTo(b) > 0; }
        public static bool operator <(ModVersion a, ModVersion b) { return ReferenceEquals(a, null) ? !ReferenceEquals(b, null) : a.CompareTo(b) < 0; }

        /// <summary>The same version named two ways ("Version 0.0.1" and "0.0.1 (build 38.5)").</summary>
        public static bool Same(string a, string b)
        {
            var x = Parse(a); var y = Parse(b);
            if (x == null || y == null) return string.Equals(a, b, StringComparison.OrdinalIgnoreCase);
            return x.Equals(y);
        }
    }

    static class LauncherInfo
    {
        public const string Version = "0.0.85.1";
        /// <summary>The launcher's own build number. version.json's "launcher_build" above this offers the update even
        /// when the mod version is the same (a launcher-only hotfix). 1 = the first 0.0.5/0.0.6 launchers, 2 = the
        /// Trim(Char) hotfix with self-update, 3 = ready-made mod files (players never build), 4 = opt-in crash, bug and play stats reports, 5 = VR lost / headset not connected: never left flat, 6 = one click back to the previous version (Revert), 7 = mod Update 39.1.1: VR retries the eye images (swapchain) instead of falling back to flat screen, 8 = the mod's own Python and newer-build mod files are checked after every install, update and start (missing python\ or older modules are downloaded again, nothing for players to install), and a blank or placeholder repository setting falls back to lecutis7of9/HEROVR, 9 = mod Version 0.0.62: Revert offers both 0.0.6 and 0.0.5, and a crash log falls back to %TEMP% when the settings folder fails (0.0.62.2: a launcher started from outside the install switches to the newer installed one instead of offering the same update again; a VR session that stops with an error always says why in a window, never only resetting PLAY VR), 10 = the HERO VR launcher design (orb, ambient sound, slanted tiles) beside the classic one, opt-in, with automatic fallback to classic; mod Version 0.0.63 (the 0.0.62 mod unchanged), Revert offers 0.0.62, 0.0.6 and 0.0.5 (0.0.63.1), 11 = mod Version 0.0.70 ("0.0.7", the heroes), the HERO VR design's smoother orb and lag fixes (still opt-in, classic the default), Revert offers 0.0.63, 0.0.62, 0.0.6 and 0.0.5 (0.0.70.1), 12 = mod Version 0.0.71: VR starts after Stop VR (PowerShell gets its own standard input and Stop VR keeps the launcher's standard handles, so no more "[WinError 6] The handle is invalid" at finding the headset); Revert still offers 0.0.63, 0.0.62, 0.0.6 and 0.0.5 (0.0.71.1), 13 = mod Version 0.0.72 (the heroes' new models and suits; the EXPERIMENTAL confirm before updating, 0.0.63 the most recent STABLE build); Revert still offers 0.0.63, 0.0.62, 0.0.6 and 0.0.5 (0.0.72.1), 14 = mod Version 0.0.73 (SMOOTH TURN on by default, the classic design the default again, KEEP MY GAME AA, the claws credit; still EXPERIMENTAL with 0.0.63 the most recent STABLE build); Revert still offers 0.0.63, 0.0.62, 0.0.6 and 0.0.5 (0.0.73.1). 15 = mod Version 0.0.74 (SM1STYLE eye AA, the window-edge lights fix, the multiplayer server list; still EXPERIMENTAL); Revert offers 0.0.73 first, then 0.0.63, 0.0.62, 0.0.6 and 0.0.5 (0.0.74.1), 16 = mod Version 0.0.75 (the motorcycle, the Spider-Man 1 option; still EXPERIMENTAL); Revert offers 0.0.74 first, then 0.0.73, 0.0.63, 0.0.62, 0.0.6 and 0.0.5 (0.0.75.1), 17 = mod Version 0.0.75 hotfix 1 (tag v0.0.75.1, build Update 39.8.1: the freeze right after loading a save fixed; VERSION stays 0.0.75, so version.json's "launcher_build": 17 is what offers it to 0.0.75 players; still EXPERIMENTAL); Revert offers 0.0.75 first, then 0.0.74, 0.0.73, 0.0.63, 0.0.62, 0.0.6 and 0.0.5 (0.0.75.2), 18 = mod Version 0.0.76 (tag v0.0.76.1, build Update 39.9: the 0.0.76 files with VERSION 0.0.76, so every launcher offers it; still EXPERIMENTAL); Revert unchanged (0.0.76.1), 19 = mod Version 0.0.77 (tag v0.0.77, build Update 39.10: cutscenes flat / 3d / immersive, story moves, Sandman, the flat front end, the wrist minimap in progress, the ledge fix, boss damage; VERSION 0.0.77, so every launcher offers it once; still EXPERIMENTAL); Revert unchanged (0.0.77.1), 20 = launcher-only hotfix of mod Version 0.0.77 (tag v0.0.77.1: SPECIAL THANKS TO: under the subtitle on the main screen; VERSION stays 0.0.77, so version.json's "launcher_build": 20 is what offers it to 0.0.77 players, once); Revert unchanged (0.0.77.2), 21 = mod Version 0.0.78 (tag v0.0.78, build Update 39.11: immersive cutscenes by default with the CUTSCENES setting, immersive again after a pause, the game's prompts as small VR cards, a quiet log box; VERSION 0.0.78, so every launcher offers it once; still EXPERIMENTAL); Revert unchanged (0.0.78.1).</summary>
        public const int Build = 27;
        /// <summary>REVERT's one-click "Use previous version": the release this launcher's version replaces. Its version.json is read
        /// from github.com/&lt;repo&gt;/releases/download/&lt;tag&gt;/version.json (no API, no limit) and its zip is SHA-256 checked.</summary>
        public const string PreviousTag = "v0.0.83";
        /// <summary>Build 17: this launcher's mod is a hotfix of that release (same VERSION, newer PORT-VERSION), so REVERT offers it
        /// while the hotfix build (HotfixBuild) is installed even though the version numbers are equal.</summary>
        public const string HotfixOf = "v0.0.75";
        public const string HotfixBuild = "Update 39.8.1";
        /// <summary>Build 9 (Version 0.0.62): every release REVERT offers in one click, newest first. Each is installed the same way.
        /// Build 10 (Version 0.0.63): 0.0.62 (launcher build 9) first. Build 11 (Version 0.0.70): 0.0.63 (launcher build 10) first. Build 12 (Version 0.0.71): the same list (0.0.70 is not offered: it is the version this fix replaces). Build 13 (Version 0.0.72): the same list (0.0.63 stays the STABLE build). Build 14 (Version 0.0.73): the same list (0.0.63 stays the STABLE build). 0.0.74 test 10 (still build 14): 0.0.73 first, the STABLE build to go back to. Build 15 (Version 0.0.74): 0.0.73 (launcher build 14) first, then 0.0.63 and older. Build 16 (Version 0.0.75): 0.0.74 (launcher build 15) first, then 0.0.73, 0.0.63 and older. Build 17 (0.0.75 hotfix 1, v0.0.75.1): 0.0.75 (launcher build 16) first, then 0.0.74, 0.0.73, 0.0.63 and older.
        /// The oldest stays last (PreviousManifestUrl, as build 8).</summary>
        public static readonly string[] PreviousTags = { "v0.0.83", "v0.0.82", "v0.0.81", "v0.0.80", "v0.0.79", "v0.0.78", "v0.0.75", "v0.0.74", "v0.0.73", "v0.0.63", "v0.0.62", "v0.0.6", "v0.0.5" };
        /// <summary>The name shown to players: window title, taskbar, dialogs, wordmark. Internal names (exe, settings folder,
        /// mutex, release manifest, update zips) stay "SM2 VR" so existing installs and settings keep working.</summary>
        public const string Title = "HERO VR";
        public const string UserAgent = "SM2VR-Launcher/" + Version;
    }
}
