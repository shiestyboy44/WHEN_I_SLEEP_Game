using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace WIS
{
    /// <summary>What the game remembers between visits: the chapter you reached, what you did, and the endings you found.</summary>
    [Serializable]
    public class Save
    {
        [Serializable] public class End { public string kind; public int seen; public List<string> who = new List<string>(); }
        public string chapter = ""; public List<string> flags = new List<string>(); public List<End> ends = new List<End>(); public List<string> reached = new List<string>();

        static Save _i; public static Save I { get { if (_i == null) _i = Read(); return _i; } }
        static string PathName => Path.Combine(Application.persistentDataPath, "save.json");
        static Save Read()
        {
            try { if (!In.bot && File.Exists(PathName)) return JsonUtility.FromJson<Save>(File.ReadAllText(PathName)) ?? new Save(); } catch (Exception e) { Debug.LogWarning("Save could not be read: " + e.Message); }
            return new Save();
        }
        public void Write()
        {
            if (In.bot) return;
            try { var t = PathName + ".new"; File.WriteAllText(t, JsonUtility.ToJson(this, true)); if (File.Exists(PathName)) File.Delete(PathName); File.Move(t, PathName); } catch (Exception e) { Debug.LogWarning("Save could not be written: " + e.Message); }
        }
        public End Of(string kind) => ends.Find(e => e.kind == kind);
    }
}
