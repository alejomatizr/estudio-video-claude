#!/usr/bin/env node
// Precalcula física con Rapier (tools/physics) a una tabla por cuadro, para HyperFrames:
// la página solo lee la tabla en draw(t) → se puede saltar a cualquier cuadro (sin simular en vivo).
//
// Uso:  node scripts/physics_bake.mjs <escena.mjs> -o <salida.json> [--fps 30] [--seconds 4] [--substeps 4]
//       node scripts/physics_bake.mjs --demo -o /tmp/demo.json      (cajas que caen sobre un piso)
//
// <escena.mjs> exporta `build(R, world)` que crea los cuerpos y devuelve [{name, body}] a registrar.
// Salida: {fps, frames, bodies:[name…], data:[[x,y,z,qx,qy,qz,qw]×cuerpos]×cuadros}
import { pathToFileURL } from "node:url";
import { writeFileSync } from "node:fs";
import { createHash } from "node:crypto";

const R = (await import(new URL("../tools/physics/node_modules/@dimforge/rapier3d-compat/dist/rapier.mjs", import.meta.url))).default;
await R.init();

const a = process.argv.slice(2);
const opt = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
const fps = +opt("--fps", 30), seconds = +opt("--seconds", 4), sub = +opt("--substeps", 4);
const out = opt("-o");
const scenePath = a.find((x, i) => !x.startsWith("-") && !["-o", "--fps", "--seconds", "--substeps"].includes(a[i - 1]));

function demo(R, world) {
  world.createCollider(R.ColliderDesc.cuboid(10, 0.1, 10));               // piso fijo
  const list = [];
  for (let i = 0; i < 6; i++) {
    const body = world.createRigidBody(R.RigidBodyDesc.dynamic()
      .setTranslation((i % 3) * 0.6 - 0.6, 2 + i * 0.9, (i % 2) * 0.3)
      .setRotation({ x: 0.1 * i, y: 0, z: 0.05 * i, w: 1 }));
    world.createCollider(R.ColliderDesc.cuboid(0.25, 0.25, 0.25).setRestitution(0.3), body);
    list.push({ name: `caja${i}`, body });
  }
  return list;
}

const world = new R.World({ x: 0, y: -9.81, z: 0 });
world.timestep = 1 / (fps * sub);
const build = a.includes("--demo") ? demo : (await import(pathToFileURL(scenePath).href)).build;
const bodies = build(R, world);

const frames = Math.round(seconds * fps), data = [];
for (let f = 0; f < frames; f++) {
  data.push(bodies.map(({ body }) => {
    const p = body.translation(), q = body.rotation();
    return [p.x, p.y, p.z, q.x, q.y, q.z, q.w].map(v => +v.toFixed(5));
  }));
  for (let s = 0; s < sub; s++) world.step();
}
const json = JSON.stringify({ fps, frames, bodies: bodies.map(b => b.name), data });
if (out) writeFileSync(out, json);
console.log(`${frames} cuadros, ${bodies.length} cuerpos, sha1 ${createHash("sha1").update(json).digest("hex").slice(0, 12)}${out ? " → " + out : ""}`);
