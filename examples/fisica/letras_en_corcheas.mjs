// Física del título "DROP 01" (v2): fichas que caen en un plano (x/y, giro solo en z). 1 m = 100 px; piso en y = 0.
// Cada ficha se suelta en t = 0 desde una altura tal que su primer golpe cae en una corchea de 124 BPM:
// golpe k en t = IMPACT + k·(60/124/2)  →  y0 = s/2 + g·t²/2 (caída libre desde el reposo).
const G = 9.81, IMPACT = 1.30, EIGHTH = 60 / 124 / 2, S = 1.7;
export function build(R, world) {
  world.createCollider(R.ColliderDesc.cuboid(30, 0.5, 5).setTranslation(0, -0.5, 0).setFriction(0.9));
  world.createCollider(R.ColliderDesc.cuboid(0.5, 30, 5).setTranslation(-10.2, 30, 0));
  world.createCollider(R.ColliderDesc.cuboid(0.5, 30, 5).setTranslation(10.2, 30, 0));
  const L = ["D", "R", "O", "P", "0", "1"];
  const X = [-5.75, -3.75, -1.75, 0.25, 3.35, 5.4];
  const ang = [0.03, -0.04, 0.02, -0.03, 0.04, -0.2];
  return L.map((c, i) => {
    const t = IMPACT + i * EIGHTH;
    const y0 = S / 2 + 0.5 * G * t * t;
    const a = ang[i];
    const body = world.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(X[i], y0, 0)
      .setRotation({ x: 0, y: 0, z: Math.sin(a / 2), w: Math.cos(a / 2) })
      .enabledTranslations(true, true, false).enabledRotations(false, false, true)
      .setLinearDamping(0).setAngularDamping(0.5));
    world.createCollider(R.ColliderDesc.cuboid(S / 2, S / 2, 0.4).setRestitution(0.18).setFriction(0.8).setDensity(1.0), body);
    return { name: `${c}${i}`, body };
  });
}
