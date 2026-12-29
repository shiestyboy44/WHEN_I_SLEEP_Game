namespace WIS
{
    /// <summary>The player: where Ray is, which way he looks, how fast he may go.</summary>
    public static class P
    {
        public class Self { public Node g; public Npc n; public void struggle(double ph) => n.struggle(ph); }
        public static readonly Vec pos = new Vec(); public static double yaw, pitch, relYaw, eye = 1.62, eyeY = 1.62, moved; public static double[] yawLimit; public static bool crouch, running;
        public static Vehicle riding; public static Vec seat; public static double seatEye;
        static Self _self;
        /// <summary>Ray's own body, for the shots that see him from outside. Made when somebody asks for it.</summary>
        public static Self model { get { if (_self == null || !_self.g) { var n = G.spawn("_self", C.owen, pos.x, pos.z); n.solid = false; n.p.g.visible = false; _self = new Self { g = n.p.g, n = n }; } return _self; } }
        public static void Forget() { _self = null; riding = null; yawLimit = null; crouch = running = false; }

        /// <summary>Sit where the seat is, after the vehicle has moved.</summary>
        public static void Ride() { var w = riding.obj.toWorld(seat.x, seat.y, seat.z); pos.set(w.x, 0, w.z); eyeY = w.y + seatEye; yaw = riding.obj.rotation.y + Math.PI + relYaw; }
        static double step, bob;
        public static void Tick(double dt)
        {
            if (In.Look.sqrMagnitude > 0) G.look(In.Look.x, -In.Look.y);
            if (In.Turn != 0 && !G.scrubbing) G.look(In.Turn * dt * 2.2, 0);
            if (riding != null) { Ride(); return; }
            bool locked = G.busy > 0 || G.lockMove || G.scrubbing; double ix = locked ? 0 : In.Move.x, iy = locked ? 0 : In.Move.y;
            crouch = !locked && In.Crouch; bool run = In.Run && !crouch; double speed = (crouch ? 1.0 : run ? 3.5 : 2.0) * G.speedMul; running = run && (ix != 0 || iy != 0);
            eye += ((crouch ? 1.02 : G.eye) - eye) * Math.min(1, dt * 10);
            bool moving = false;
            if (ix != 0 || iy != 0)
            {
                var f = G.fwd(); double ox = pos.x, oz = pos.z, x = ox + (f.x * iy - f.z * ix) * speed * dt, z = oz + (f.z * iy + f.x * ix) * speed * dt;
                Collide(ref x, ref z, .28); pos.set(x, 0, z); G.loopX?.Invoke(pos);
                double d = Math.hypot(x - ox, z - oz); moved += d; step += d; bob += d * 5.2; G.Stir(); moving = d > 1e-5;
                if (step > (run ? .95 : .72)) { step = 0; A.step(crouch); }
            }
            eyeY = eye + (moving ? Math.sin(bob) * .03 : 0);
        }
        static void Collide(ref double x, ref double z, double r)
        {
            Solids.Slide(ref x, ref z, r);
            foreach (var n in G.npcs.Values)
            {
                if (!n.solid || n.id == "_self" || !n.p.g.visible) continue; var q = n.p.g.position; double dx = x - q.x, dz = z - q.z, d = Math.hypot(dx, dz), rr = r + n.r;
                if (d < rr && d > 1e-6) { x = q.x + dx / d * rr; z = q.z + dz / d * rr; }
            }
            Solids.Slide(ref x, ref z, r); var b = G.map.bounds; if (b != null) { x = Math.clamp(x, b.x0, b.x1); z = Math.clamp(z, b.z0, b.z1); }
        }
    }
}
