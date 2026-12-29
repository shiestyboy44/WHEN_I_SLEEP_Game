using UnityEngine;
using UnityEngine.InputSystem;

namespace WIS
{
    /// <summary>Keyboard, mouse and gamepad as the handful of things you can do. The test player presses the same buttons.</summary>
    public static class In
    {
        /// <summary>Set by the automatic test: it "presses" these instead of a person.</summary>
        public static bool bot; public static Vector2 botMove; public static bool botUse, botRun, botCrouch, botPull; static bool botUseWas;

        public static Vector2 Move, Look; public static float Turn;
        public static bool Use, UseDown, Run, Crouch, Pull, PullDown, Back, Up, Down, Left, Right, Click, AnyDown, Skip; public static int Digit = -1; public static bool Pad;
        static bool stickUp, stickDown, stickLeft, stickRight; static float repeat;

        public static void Read()
        {
            Move = Look = Vector2.zero; Turn = 0; Use = UseDown = Run = Crouch = Pull = PullDown = Back = Up = Down = Left = Right = Click = AnyDown = Skip = false; Digit = -1;
            var k = Keyboard.current; var m = Mouse.current; var g = Gamepad.current;
            if (k != null)
            {
                Move += new Vector2((k.dKey.isPressed ? 1 : 0) - (k.aKey.isPressed ? 1 : 0), (k.wKey.isPressed ? 1 : 0) - (k.sKey.isPressed ? 1 : 0)); Move.y += (k.upArrowKey.isPressed ? 1 : 0) - (k.downArrowKey.isPressed ? 1 : 0);
                Turn += (k.rightArrowKey.isPressed ? 1 : 0) - (k.leftArrowKey.isPressed ? 1 : 0);
                Use |= k.eKey.isPressed || k.spaceKey.isPressed || k.enterKey.isPressed; UseDown |= k.eKey.wasPressedThisFrame || k.spaceKey.wasPressedThisFrame || k.enterKey.wasPressedThisFrame;
                Run |= k.leftShiftKey.isPressed || k.rightShiftKey.isPressed; Crouch |= k.cKey.isPressed || k.leftCtrlKey.isPressed; Pull |= k.qKey.isPressed; PullDown |= k.qKey.wasPressedThisFrame;
                Back |= k.escapeKey.wasPressedThisFrame; Up |= k.wKey.wasPressedThisFrame || k.upArrowKey.wasPressedThisFrame; Down |= k.sKey.wasPressedThisFrame || k.downArrowKey.wasPressedThisFrame;
                Left |= k.aKey.wasPressedThisFrame || k.leftArrowKey.wasPressedThisFrame; Right |= k.dKey.wasPressedThisFrame || k.rightArrowKey.wasPressedThisFrame;
                AnyDown |= k.anyKey.wasPressedThisFrame; if (k.anyKey.wasPressedThisFrame) Pad = false;
                for (int i = 0; i < 9; i++) if (k[Key.Digit1 + i].wasPressedThisFrame) Digit = i;
            }
            if (m != null) { Look += m.delta.ReadValue() * .0022f * (float)Settings.mouse; Click |= m.leftButton.wasPressedThisFrame; AnyDown |= Click; Use |= m.leftButton.isPressed && G.started && !Menus.open; if (m.delta.ReadValue().sqrMagnitude > 4) Pad = false; }
            if (g != null)
            {
                var l = g.leftStick.ReadValue(); var r = g.rightStick.ReadValue(); Move += l + g.dpad.ReadValue() * 0; Look += new Vector2(Mathf.Sign(r.x) * r.x * r.x, Mathf.Sign(r.y) * r.y * r.y) * (2.7f * Time.unscaledDeltaTime) * (float)Settings.mouse;
                Use |= g.buttonSouth.isPressed; UseDown |= g.buttonSouth.wasPressedThisFrame; Run |= g.leftTrigger.isPressed || g.leftStickButton.isPressed; Crouch |= g.buttonEast.isPressed; Pull |= g.buttonNorth.isPressed; PullDown |= g.buttonNorth.wasPressedThisFrame;
                Back |= g.startButton.wasPressedThisFrame || Menus.open && g.buttonEast.wasPressedThisFrame;
                bool su = l.y > .5f, sd = l.y < -.5f, sl = l.x < -.5f, sr = l.x > .5f;
                Up |= g.dpad.up.wasPressedThisFrame || su && !stickUp; Down |= g.dpad.down.wasPressedThisFrame || sd && !stickDown; Left |= g.dpad.left.wasPressedThisFrame || sl && !stickLeft; Right |= g.dpad.right.wasPressedThisFrame || sr && !stickRight;
                stickUp = su; stickDown = sd; stickLeft = sl; stickRight = sr; if (l.sqrMagnitude > .2f || r.sqrMagnitude > .2f || g.buttonSouth.isPressed) Pad = true; AnyDown |= g.buttonSouth.wasPressedThisFrame || g.startButton.wasPressedThisFrame;
            }
            if (bot) { Move = botMove; Look = Vector2.zero; Turn = 0; Use = botUse; UseDown = botUse && !botUseWas; Run = botRun; Crouch = botCrouch; Pull = botPull; botUseWas = botUse; }
            if (Move.sqrMagnitude > 1) Move.Normalize();
        }
        /// <summary>The name of the use button, as the prompts show it.</summary>
        public static string UseName => Pad ? "A" : "E";
        public static Vector2 Mouse01 { get { var m = Mouse.current; if (m == null) return Vector2.one * -1; var p = m.position.ReadValue(); return new Vector2(p.x / Screen.width, p.y / Screen.height); } }
        public static bool MouseMoved => Mouse.current != null && Mouse.current.delta.ReadValue().sqrMagnitude > .5f;
    }
}
