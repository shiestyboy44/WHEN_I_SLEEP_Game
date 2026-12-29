using System.Reflection;
namespace WIS
{
    /// <summary>What Ray has done. The story asks these questions again and again.</summary>
    public static class F
    {
        public static bool ATE_D4, DEFIED_FIRE_D3, DEFIED_LISTEN_D4, DEFIED_MAN_D3, DEFIED_OFFICE_D4, DEFIED_WOMAN_D3, GARAGE_LIGHT_LEFT_ON, HAS_BEAR, INSTRUCTION_BREAKFAST, INSTRUCTION_KEY, INSTRUCTION_LISTEN, INSTRUCTION_OFFICE, OBEYED_FIRE_D3, OBEYED_LISTEN_D4, OBEYED_MAN_D3, OBEYED_OFFICE_D4, OBEYED_WOMAN_D3, PLAYED_LILY_D1, PLAYED_LILY_D2, PLAYED_LILY_D5, lightOff;
        public static int day = 1; public static double[] lastSafe;
        static FieldInfo[] Flags => System.Array.FindAll(typeof(F).GetFields(BindingFlags.Public | BindingFlags.Static), f => f.FieldType == typeof(bool));
        public static void Clear() { foreach (var f in Flags) f.SetValue(null, false); day = 1; lastSafe = null; }
        public static bool Get(string k) { var f = typeof(F).GetField(k); return f != null && (bool)f.GetValue(null); }
        public static void Set(string k, bool v) => typeof(F).GetField(k)?.SetValue(null, v);
        public static System.Collections.Generic.List<string> Raised() { var l = new System.Collections.Generic.List<string>(); foreach (var f in Flags) if ((bool)f.GetValue(null)) l.Add(f.Name); return l; }
    }
}
