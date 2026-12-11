# SHPLOINGUS-OWNER-0613: light streaming over chunks is still broken and the growth and shape of the trees needs to not b

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0613`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0613` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `6a16cfd2-3f53-476d-b260-48a8d8f8129f`, turn `seq 1364`, at `2026-10-25T22:12:21Z` |

## The owner turn, in full

```
light streaming over chunks is still broken and the growth and shape of the trees needs to not be hand rolled



2:56 PM
Freebuff

Worked for 2m 23s

Ran commands

AI Observability – Observe and optimize AI products in PostHog
Ad
Trace every generation, score quality with evals, alert on anomalies, and turn findings into PRs.
posthog.com ↗
I found two distinct light paths that could be what you're seeing, and they need different fixes. Before I spend a pass on the wrong one:


Ran a tool, ran commands

Questions
1 question(s)
success
1 question(s)

What does "light streaming over chunks is still broken" look like on screen? I can see three different causes in the code and they need different fixes.
→ A chunk streams in unlit

Thinking
"A chunk streams in unlit" — light does not arrive with the chunk; the frame's scene build asks the field for each corner at build time (field.at(cell) during mesh build), which queues missing cells. Then the worker measures, adopts, but the chunk's mesh/vertex light was already built with the fallback (the rig). And since the mesh isn't rebuilt when light lands (scene keyed by light_epoch + held), the chunk stays unlit until the next light epoch (~1.7 s) — and held is zero because the material light is not a scene input any more (PATCH-074 note: "the material's light is not a scene input any more ... held is zero on every frame"). So a chunk streams in, is built with rig light, and its per-corner bands never re-enter the scene because the scene key doesn't move when measurements land.

Wait — but where does the mesh store light? The vertex light is per corner in the mesh (228k corner asks). If fs_main reads atmosphere+shadow map (not the corner light), then per-corner light isn't used at all... The audit says: "Left as named debt: folding WorldLight's six bands into the one shader format so a chunk arrives with its light attached".

Let me understand the actual light usage: field.at(cell) is called during the scene build and the result winds up in the mesh's corner light, which the shader may or may not read. Given the note "the material's light is not a scene input any more (PATCH-074): fs_main reads the atmosphere and the frame's shadow map, so the light key does not move with a measured cell and held is zero on every frame" — the light field's bands are no longer used for shading! If so, a chunk with no measurement would still be lit by the shader's atmosphere+shadow. Then "streams in unlit" is something else: maybe the chunk's shadow data is missing, or its mesh isn't uploaded, or the light field's contribution is used for the sky/ambient...

I need to read the scene build's use of field.at and the shading path. Let me grep for .at( in scene.rs and see what happens to missing cells, plus held semantics.

Then the fix for "a chunk streams in unlit": make the chunk's light arrive with it — i.e., the scene build must not draw a chunk whose light is unmeasured, or the mesh must be rebuilt when the chunk's light lands (scene key includes the field version), or the fallback rig must be the full light (not zero).

Let me look. Time is limited; be surgical.


Run
cd /c/Users/ala/Documents/shploingus-clean && grep -n "field.at\|light.at\|\.at(cell\|bands" crates/voxel-client/src/scene.rs | head -30; echo ===; sed -n '2820,2860p' crates/shploingus/src/main.rs
cd /c/Users/ala/Documents/shploingus-clean && grep -n "field.at\|light.at\|\.at(cell\|bands" crates/voxel-client/src/scene.rs | head -30; echo ===; sed -n '2820,2860p' crates/shploingus/src/main.rs

stdout:
37:/// A callback that gives the world's light at a cell, in band order (B3, B4, B5).
43:/// world whose shaper layer does not produce the field at all has no measurement
106:    /// The world's light at this corner's cell, in band order (B3, B4, B5):
482:    /// This states the other side of the same law: the six bands a corner the sampler measured
484:    /// vertices are [`Scene::probe`]'s, and the bands are the ones [`Vertex`] already holds.
954:                    bands: [f32; 6],
968:                light_direct: [bands[0], bands[1], bands[2]],
969:                light_diffuse: [bands[3], bands[4], bands[5]],
974:        // One corner's light flag and bands, measured **at the corner's own address**. The point
981:                Some(bands) => (1u32, bands),
991:        // every one of its four corners was measured, and each corner carries its own bands.
1017:                        let (_, bands) = measure(place([
1031:                            bands,
1047:                // where one attaches. The flag and the bands come from the one rule above; bands
1127:                    // face measured at all four, an unmeasured lattice sample carries zero bands
1161:                        for (corner, (_, bands)) in corners.iter().zip(samples) {
1171:                                bands,
1218:                                let (_, bands) = sampled[at];
1224:                                    bands,
1280:    /// A corner carries light only when the field **measured** the cell it stands in: the bands are
1826:        // 3. The light, round-robin: a chunk whose bands are a revision behind is re-emitted in
2335:        /// keeps both triangles together; bands stay per-corner, so no detail
2374:        // And the measured corners kept their own bands (only the flag is
2378:            "sharing the flag flattened the bands too"
3027:            let bands = move |_: [f64; 3]| Some([light as f32, 0.0, 0.0, 0.0, 0.0, 0.0]);
3029:                (Scene::build_with_light(streamer.meshes(), [0.0; 3], &bands, None, None), true)
3108:        // **A field with a measurement does move the key**: those bands are the corner's, not the
3134:            let light = crate::field::light_at(&field);
3209:    /// This is the pin for the defect this pass repaired. The draft asked the field at
3885:    // below put a face through that second path with a field attached and read the drawn profile
===
        // This is the whole of what "the world is lit by measurement" means in the code: the same
        // scene, built by the constructor that asks the world's field at every corner — and by the
        // record-format constructor when there is no field, which is the frame this game drew
        // before the field existed rather than a dark one. `Scene::build_with_light`'s own doc
        // states why the two are constructors rather than a flag, and
        // `renderer::tests::the_quad_format_and_the_vertex_format_draw_the_same_surface` is what
        // holds them to one picture.
        // **The light's own frame, before the scene that draws it**: adopt what the worker has
        // finished, answer its tree questions by handle, and hand it the next batch. This is the
        // whole of the field's cost on this thread — three channel operations and a bounded
        // handshake — and it is timed into the scene stage because it is the scene's light.
        self.pump_light();
        let field = self.light_field.take();
        // **The light's revision is the field's, not the cadence's.** A corner carries light only
        // when the field measured the cell it stands in; a field holding nothing leaves every corner
        // on the rig, which the shader reads from a uniform written whether the geometry was rebuilt
        // or not. So the atmosphere's tick moves this key only when the field has something to say
        // about a corner — without it, every cadence frame walked the resident meshes to rebuild the
        // bytes it already had.
        let held = field.as_ref().map(|f| f.borrow().held()).unwrap_or(0);
        // **The light's key is the cadence, once there are cells to draw with.** The rebuild is
        // also the ask — every corner is asked, and a stale one is queued for a re-march — so the
        // cadence is the rate at which the drawn cells are kept current, and a field holding
        // nothing still moves nothing.
        // ---- the light horizon, streamed from the octrees ----------------
        // **The frame's own occlusion field, moved with the eye and fed by the chunks the
        // streamer holds.** The cube is recentred on the eye's chunk; a crossing shifts it, and
        // the loop below stamps the chunks that are resident and not yet represented, a bounded
        // number per frame. That is what "streamed" means here: the light the fragment marches
        // arrives with the world rather than in one build behind it, and a chunk that has not
        // landed yet reads as unmeasured for the frames it is absent (its direct shadow is still
        // the shadow map's, which is drawn from the geometry that is present).
        // Nine a frame: a crossing only owes the chunks that entered (docs/lighting-sky-and-moon.md,
        // "The horizon's streaming rules").
        const HORIZON_CHUNKS_PER_FRAME: usize = 9;
        if let Some(graphics) = self.graphics.as_mut() {
            let eye = self.camera.position_m;
            graphics.world.horizon_recenter(eye);
            if let Some(streamer) = self.streamer.as_ref() {
                // A chunk the window dropped leaves its trees behind; the volume must drop its cells.
                let resident: std::collections::BTreeSet<(i32, i32, i32)> =

Thinking
So the scene carries per-corner bands when measured; unmeasured corners carry flag 0 and fall back to the rig in the shader. So a chunk streaming in should be lit by the rig (not unlit) — unless the shader treats flag 0 as black. The user says "a chunk streams in unlit". Possibly because the shader uses light_direct/light_diffuse bands and ignores the fallback flag for that path.

Let me check the shading shader's use of the flag/bands and the fallback. grep shading.wgsl for light_direct / has_light / measured.


Ran 2 terminal commands

Run
cd /c/Users/ala/Documents/shploingus-clean && grep -n "light_direct\|light_diffuse\|measured\|has_light\|unmeasured" crates/voxel-client/src/shading.wgsl | head -30; echo ===; grep -rn "light_direct" crates/voxel-client/src/*.rs | head -20
cd /c/Users/ala/Documents/shploingus-clean && grep -n "light_direct\|light_diffuse\|measured\|has_light\|unmeasured" crates/voxel-client/src/shading.wgsl | head -30; echo ===; grep -rn "light_direct" crates/voxel-client/src/*.rs | head -20

stdout:
35:    // scale the ladder's footprint is measured with; `y` is how much dither the
102:// frame, for the whole resident window**: measured on the shipped world, 57,673
193:    // frame's edges do not move when it is removed (the witness measured both variants).
303:    @location(5) light_direct: vec3<f32>,
304:    @location(6) light_diffuse: vec3<f32>,
308:    // is measured as zero — and a lit surface must not be handed back to the rig
331:    @location(6) light_direct: vec3<f32>,
332:    @location(7) light_diffuse: vec3<f32>,
384:    out.light_direct = in.light_direct;
385:    out.light_diffuse = in.light_diffuse;
393:    // the quad format does. Answering 1 here would read the zeros as a measured flat albedo.
507:    out.light_direct = vec3<f32>(0.0);
508:    out.light_diffuse = vec3<f32>(0.0);
668:    // **The body is the cuboid the model measured** — a cube of the record's half-extent on the
742:/// itself long before the sky: every cloud line arrived one flat violet, measured on the shipped
970:// and no stencil reads the same kind of number as a measured corner's diffuse band.
1353:    // had been measured and one that had not. The shader no longer branches on `light_present`,
1413:        // regression this rule removes. Unmeasured entirely, the map answers, which is the light
1424:    // the ambient it receives is `view + (1 − view)·albedo` — the fragment's own measured
===
crates/voxel-client/src/quad.rs:114:    pub light_direction: [f64; 3],
crates/voxel-client/src/quad.rs:224:            (body.light_direction[0] as f32).to_bits(),
crates/voxel-client/src/quad.rs:225:            (body.light_direction[1] as f32).to_bits(),
crates/voxel-client/src/quad.rs:226:            (body.light_direction[2] as f32).to_bits(),
crates/voxel-client/src/quad.rs:460:            light_direction: [0.0, 1.0, 0.0],
crates/voxel-client/src/quad.rs:477:            light_direction: [0.0, -0.25, 1.0],
crates/voxel-client/src/quad.rs:492:            light_direction: [0.0; 3],
crates/voxel-client/src/renderer.rs:4226:        let light = record.light_direction;
crates/voxel-client/src/scene.rs:110:    pub light_direct: [f32; 3],
crates/voxel-client/src/scene.rs:142:            light_direct: [0.0; 3],
crates/voxel-client/src/scene.rs:186:            // light_direct (B3, B4, B5)
crates/voxel-client/src/scene.rs:220:        for v in self.light_direct.iter().chain(self.light_diffuse.iter()) {
crates/voxel-client/src/scene.rs:493:        light_direct: [f32; 3],
crates/voxel-client/src/scene.rs:502:            light_direct,
crates/voxel-client/src/scene.rs:514:        light_direct: [f32; 3],
crates/voxel-client/src/scene.rs:537:                light_direct,
crates/voxel-client/src/scene.rs:968:                light_direct: [bands[0], bands[1], bands[2]],
crates/voxel-client/src/scene.rs:2371:                v.light_direct
crates/voxel-client/src/scene.rs:2377:            scene.vertices.iter().any(|v| v.light_direct != [0.0; 3]),
crates/voxel-client/src/scene.rs:2453:            v.light_direct[0]

Run
cd /c/Users/ala/Documents/shploingus-clean && sed -n '1340,1430p' crates/voxel-client/src/shading.wgsl
cd /c/Users/ala/Documents/shploingus-clean && sed -n '1340,1430p' crates/voxel-client/src/shading.wgsl

stdout:
    //
    // **This is the frame's light in one uniform and one shadow tap, and that is the point.**
    // PATCH-074 first transcribed the sky as `π · sky_radiance_rgb(n)` per fragment. That samples
    // the model's *zenith* for an up-facing normal — the darkest direction a single-scattering
    // sky has (`0.591` horizon against `3.9e-5` zenith at the crossing, `skylight.rs`'s own
    // figures) — so the ground went black while the trunks' horizon-facing sides stayed lit, which
    // is exactly the picture the player reported. It was also eight band iterations of `exp` per
    // fragment against a shadow map's one tap, which is why it streamed slower than the shadows.
    // The dome's mean is frame-global and the CPU already computes it; the shader samples it.
    //
    // **The per-corner bands are no longer a light.** They are the CPU field's measurement, and
    // that field is a demand queue marched cell by cell; reading it here made the light arrive
    // chunk by chunk, long after the geometry, and made the shading differ between a chunk that
    // had been measured and one that had not. The shader no longer branches on `light_present`,
    // and both branches of the retired law are gone. The vertex format still carries the bands (a
    // mesh is a format's, not this pass's to shrink); nothing in this file reads them.
    var sky = rig.ambient.rgb;
    var beams = vec3<f32>(0.0);
    // **The beam's direction is the frame's one Sun/Moon direction**, read from the rig uniform;
    // it is the direction *of the beam*, not a second light. A per-corner direction is the next
    // slice's input (M1.2/M2.0), and until it exists this is the only direction the frame has.
    var beam_dir = vec3<f32>(0.0, 1.0, 0.0);
    var beam_known = false;
    if (rig.count.x > 0u) {
        beams = rig.lights[0].colour.rgb * rig.lights[0].direction.w;
        beam_dir = normalize(rig.lights[0].direction.xyz);
        beam_known = true;
    }
    // **The map says how much of the beam arrives; it does not replace the beam.** It is drawn
    // from the scene's corners every frame and covers the shipped window, so the beam follows an
    // edit on the frame the new mesh is drawn, past any cell a build last asked about. It is the
    // **far** field's answer, though: a 0.56 m texel with a 2 cm normal bias, which at a grazing
    // beam cuts a straight line across a face the geometry says is lit. The subvoxel march below
    // is finer than that, so it refuses this map wherever it has a measurement of its own.
    var beam_visibility = 1.0;
    if (beam_shadow.direction.w > 0.5) {
        beam_visibility = sun_visibility(in.eye_rel, n);
    }
    // **The streamed horizon, at the fragment's own cell.** The shadow map can say whether the
    // beam is behind the world from one direction; it cannot say how much of the **dome** a cell
    // can see, and it knows nothing about the air the far field crossed. This is the second
    // measurement: the same resident octrees the world is meshed from, stamped a metre at a time
    // as the chunks stream in, marched here toward the beam and along the stencil's three sky
    // rays. The beam keeps the shadow map's finer texels and takes the march as well — a cell
    // behind a wall the map's box does not cover is still dark — and the ambient is the march's
    // own share of the atmosphere's radiance.
    //
    // **The Moon is in the two colours, not in a third ray.** At night `beams` is the solver's
    // `moonlight` — the Sun's bands reflected off the Moon's own declared reflectance — and by day
    // the Moon's scattered term is already inside `sky_radiance_rgb`, which is where `rig.ambient`
    // came from. The march decides how much of either reaches this cell, so a cave under a cliff
    // loses the moonlight it cannot see rather than receiving a uniform night.
    //
    // **Half a cell along the normal** leaves the fragment's own cell, which is the geometry it
    // is drawn on; without it every surface would shadow itself on the first tap.
    let horizon_point = in.eye_rel + n * (HORIZON_CELL_M * 0.5);
    if (beam_known) {
        // **The water the beam crossed, on the beam's own ray.** The air's reddening is already in
        // `lights[0]` (`Sky::sun` is the transmitted band); the droplets above *this* fragment are
        // not, and they are what a beam under a cloud bank loses. Applied before the visibility
        // terms and touching neither of them.
        beams *= beam_cloud_filter(in.eye_rel, beam_dir);
        let marched = horizon_transmittance(horizon_point, beam_dir, HORIZON_REACH_M);
        // **Only the band that is finer than the map may overrule it, in either direction.** The
        // fine band reads the world's own subvoxels as far as its box reaches; inside that range
        // the map's half-metre texel and its 2 cm normal bias are not a second opinion — they are
        // a coarse one, which is what drew a straight edge across a face the geometry says is lit.
        // So a fine hit is a refusal the map cannot argue with, and a fine clear is the beam.
        //
        // **The coarse band is refused here and answers the dome only.** Past the fine box it is
        // an 8 m summary: an occluder it finds is real, but so is the lit ground beside it, and
        // the shadow map still covers that range at 0.28 m. Letting eight metres subtract from
        // the beam is how the far field grew blocks of shadow the geometry does not cast — the
        // regression this rule removes. Unmeasured entirely, the map answers, which is the light
        // the far field had before the volume existed.
        if (marched.x > 0.5) {
            beam_visibility = 0.0;
        } else if (marched.y > 0.5) {
            beam_visibility = 1.0;
        }
    }
    beams *= beam_visibility;
    // **The dome, and the enclosure's own one bounce.** A cell that can see none of the sky is not
    // unlit: the walls it can see are lit by the same dome and reflect their own share of it, so
    // the ambient it receives is `view + (1 − view)·albedo` — the fragment's own measured
    // reflectance, not a constant. That is what carries light down a corridor instead of letting the
    // ambient die at the first metre of cover, and it is why a tunnel mouth's light fades with depth
    // rather than stopping where the rig's floor used to.
    let dome = horizon_dome(horizon_point);
    if (dome.y > 0.5) {
        let reflecting = select(vec3<f32>(1.0), base, base_present > 0.5);

Thinking
Important: the shader uses horizon_dome(horizon_point) and horizon_transmittance — the stamped horizon volume. If a chunk hasn't been stamped yet (budget), the dome/transmittance reads unmeasured. How does horizon_walk treat unmeasured? "unfilled slots read unmeasured" and the coarse band is refused. But horizon_dome might return unmeasured → ambient zero → the chunk draws dark until stamped. That's exactly "a chunk streams in unlit"!

And my earlier edit removed the far-surface block but the horizon stamping is budgeted at 9 chunks/frame. A new chunk entering near the eye is stamped within a frame or two... but the horizon walk at a fragment's cell: if the cell is in an unstamped chunk, horizon_dome returns unmeasured (y=0?), and then dome.y > 0.5 false → no ambient → black. So terrain near the edge streams in dark until stamped. Also chunks outside the horizon cube (which is 3 chunks a side = 96 m) — beyond it, unmeasured → no dome at all! Wait, horizon_dome probably falls back to the frame's ambient when unmeasured. Let me check the horizon.wgsl dome function to see the unmeasured fallback.

Also beam_visibility defaults to 1.0.

Let me read horizon.wgsl around dome/transmittance/walk for the unmeasured semantics.


Ran 2 terminal commands

Run
cd /c/Users/ala/Documents/shploingus-clean && grep -n "fn horizon_walk\|fn horizon_dome\|fn horizon_transmittance\|unmeasured\|FAR_MEASURED\|return" crates/voxel-client/src/horizon.wgsl | sed -n '1,60p'
cd /c/Users/ala/Documents/shploingus-clean && grep -n "fn horizon_walk\|fn horizon_dome\|fn horizon_transmittance\|unmeasured\|FAR_MEASURED\|return" crates/voxel-client/src/horizon.wgsl | sed -n '1,60p'

stdout:
21:    // 32 m slot of the 3×3×3 cube. A cell in an unset slot is *unmeasured*, not air — zero means
45:// The coarse word's share and stamped bit, `voxel_client::horizon`'s `FAR_SHARE`/`FAR_MEASURED`.
47:const FAR_MEASURED: u32 = 256u;
61:// "unmeasured", which hands the answer back to the shadow map on exactly the rays a corner casts.
81:    return vec2<u32>(horizon_cells[index], horizon_cells[index + 1u]);
87:    return horizon_far[u32(i.x + n * (i.y + n * i.z))];
99:    return ((horizon.coverage.x >> bit) & 1u) != 0u;
115:    return ((word >> (ordinal % 32u)) & 1u) != 0u;
132:            return true;
136:    return false;
161:fn horizon_walk(
173:        return vec4<f32>(0.0, 0.0, from_t, 0.0);
206:            return vec4<f32>(0.0, 1.0 - coarse_clear, reach_m, 1.0);
212:            return vec4<f32>(0.0, 1.0 - coarse_clear, enter, 1.0);
216:                return vec4<f32>(0.0, 0.0, enter, 0.0);
223:                return vec4<f32>(enter, 1.0, enter, 1.0);
226:                return vec4<f32>(enter, 1.0, enter, 1.0);
230:            if ((word & FAR_MEASURED) == 0u) {
231:                return vec4<f32>(0.0, 1.0 - coarse_clear, enter, 0.0);
236:    return vec4<f32>(0.0, 1.0 - coarse_clear, reach_m, 0.0);
253:fn horizon_transmittance(local: vec3<f32>, d: vec3<f32>, reach_m: f32) -> vec4<f32> {
258:        return vec4<f32>(1.0, 1.0, 0.0, 0.0);
261:        return vec4<f32>(0.0, 0.0, 0.0, 0.0);
267:        return vec4<f32>(0.0, 1.0, 0.0, 0.0);
276:    return vec4<f32>(0.0, 1.0, far.y, far.w);
284:/// volume existed, because an unmeasured ray is not a shadow.
288:        return 1.0;
295:    return select(1.0, 0.0, marched.x > 0.5) * (1.0 - marched.z);
311:fn horizon_dome(local: vec3<f32>) -> vec2<f32> {
326:    return vec2<f32>(total / 5.0, select(0.0, 1.0, measured > 2.5));

Run
cd /c/Users/ala/Documents/shploingus-clean && sed -n '296,330p' crates/voxel-client/src/horizon.wgsl; echo ===RS; sed -n '150,240p' crates/voxel-client/src/horizon.rs
cd /c/Users/ala/Documents/shploingus-clean && sed -n '296,330p' crates/voxel-client/src/horizon.wgsl; echo ===RS; sed -n '150,240p' crates/voxel-client/src/horizon.rs

stdout:
}

/// **The dome's own share at a point**, and whether the stencil was measured: `vec2(view, measured)`.
///
/// **Five directions, and the count is the CPU sampler's own** (`voxel_stream::light::SKY_STENCIL`):
/// up and four at 45°, the same rays at every fragment, so two cells' skies are comparable and a
/// cave mouth reads darker than a ridge. Five is not a hemisphere and this is not an integral; it
/// is a declared stencil, and the bounce below is what carries light past it.
///
/// **The rays are as long as the volume is**, not the fine band: a stencil that stopped at 96 m
/// would report every long corridor as open sky, which is the one answer a tunnel must not get.
///
/// **`measured` is a majority, not a unanimity**: a stencil half in the next chunk slot along is
/// still an answer about this cell, and refusing it would put a chunk-corners pattern into every
/// cave's ambient.
fn horizon_dome(local: vec3<f32>) -> vec2<f32> {
    let rays = array<vec3<f32>, 5>(
        vec3<f32>(0.0, 1.0, 0.0),
        vec3<f32>(0.70710677, 0.70710677, 0.0),
        vec3<f32>(0.0, 0.70710677, 0.70710677),
        vec3<f32>(-0.70710677, 0.70710677, 0.0),
        vec3<f32>(0.0, 0.70710677, -0.70710677),
    );
    var total = 0.0;
    var measured = 0.0;
    for (var ray = 0; ray < 5; ray = ray + 1) {
        let answer = horizon_transmittance(local, rays[ray], HORIZON_FAR_REACH_M);
        total = total + select(1.0, 0.0, answer.x > 0.5) * (1.0 - answer.z);
        measured = measured + select(0.0, 1.0, answer.y + answer.w > 0.5);
    }
    return vec2<f32>(total / 5.0, select(0.0, 1.0, measured > 2.5));
}

===RS
/// 96³ × 8 B = 6.75 MB, uploaded only on a frame whose contents moved.
pub struct HorizonStream {
    /// `HORIZON_WORDS_PER_CELL` words per cell, in `x + n·(y + n·z)` order.
    cells: Vec<u32>,
    /// **The far band**: one [`FAR_SHARE`]/[`FAR_MEASURED`] word per 8 m cell, 32³ = 256 m.
    ///
    /// It is what lets a march reach a kilometre of tunnel at a cost a frame can carry: an empty
    /// coarse cell is one compare for eight metres, and a full one stops the ray. Its grain is the
    /// chunk mesh's own second rung rather than four cells of the near band, so past the fine
    /// band's edge the answer is eight times coarser and arrives eight times cheaper — the same
    /// trade every LOD in this client makes, stated rather than implied.
    far: Vec<u32>,
    /// The world-voxel corner of cell `(0, 0, 0)`.
    anchor: [i32; 3],
    /// The world-voxel corner of far cell `(0, 0, 0)`.
    far_anchor: [i32; 3],
    /// **Chunks stamped into this anchor's cube, and the version of the tree each was stamped
    /// from** — so a chunk is walked once per version of it and an edit is walked again.
    stamped: BTreeMap<(i32, i32, i32), u64>,
    /// Whether the CPU cube has moved since the last upload.
    dirty: bool,
    buffer: wgpu::Buffer,
    far_buffer: wgpu::Buffer,
    uniform: wgpu::Buffer,
}

impl HorizonStream {
    /// The cube, empty and anchored at the origin until a frame recentres it.
    pub fn new(device: &wgpu::Device) -> Self {
        let cells = (HORIZON_CELLS * HORIZON_CELLS * HORIZON_CELLS) as usize;
        let bytes = (cells * HORIZON_WORDS_PER_CELL * 4) as u64;
        let far_cells = (HORIZON_FAR_CELLS * HORIZON_FAR_CELLS * HORIZON_FAR_CELLS) as usize;
        HorizonStream {
            cells: vec![0; cells * HORIZON_WORDS_PER_CELL],
            far: vec![0; far_cells],
            anchor: [0, 0, 0],
            far_anchor: [0, 0, 0],
            stamped: BTreeMap::new(),
            dirty: true,
            buffer: device.create_buffer(&wgpu::BufferDescriptor {
                label: Some("light-horizon"),
                size: bytes,
                usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_DST,
                mapped_at_creation: false,
            }),
            far_buffer: device.create_buffer(&wgpu::BufferDescriptor {
                label: Some("light-horizon-far"),
                size: (far_cells * 4) as u64,
                usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_DST,
                mapped_at_creation: false,
            }),
            uniform: device.create_buffer(&wgpu::BufferDescriptor {
                label: Some("light-horizon-view"),
                size: UNIFORM_BYTES,
                usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST,
                mapped_at_creation: false,
            }),
        }
    }

    /// **The two entries the world pass adds for the horizon** — the cells at binding 10 and the
    /// view at 11, after the shadow's 6–9.
    pub(crate) fn layout_entries() -> [wgpu::BindGroupLayoutEntry; 3] {
        let storage = |binding: u32| wgpu::BindGroupLayoutEntry {
            binding,
            visibility: wgpu::ShaderStages::FRAGMENT,
            ty: wgpu::BindingType::Buffer {
                ty: wgpu::BufferBindingType::Storage { read_only: true },
                has_dynamic_offset: false,
                min_binding_size: None,
            },
            count: None,
        };
        [
            storage(10),
            wgpu::BindGroupLayoutEntry {
                binding: 11,
                visibility: wgpu::ShaderStages::FRAGMENT,
                ty: wgpu::BindingType::Buffer {
                    ty: wgpu::BufferBindingType::Uniform,
                    has_dynamic_offset: false,
                    min_binding_size: None,
                },
                count: None,
            },
            storage(12),
        ]
    }

    /// The bind-group entries that pair with [`HorizonStream::layout_entries`].
    pub(crate) fn bind_entries(&self) -> [wgpu::BindGroupEntry<'_>; 3] {

Thinking
horizon_dome returns (view, measured); the shader only applies the dome when dome.y > 0.5 (measured by >2.5 of 5 rays). If a chunk isn't stamped, the rays are unmeasured → dome.y = 0 → the if doesn't run → falls through to presumably the rig ambient? Let me see what happens after the if (dome.y > 0.5) block in shading.wgsl — if there's an else that uses rig.ambient. Let me read a bit further.

If the else is missing and sky stays rig.ambient... Actually var sky = rig.ambient.rgb; then dome overrides if measured. So unmeasured → rig ambient. Not unlit.

So "chunk streams in unlit" isn't the dome.

What else? beam_visibility via sun_visibility(in.eye_rel, n) when the shadow map is present. The shadow map may not cover chunks that just streamed in? It's drawn from the scene's corners each frame, so it covers.

Alternatively "unlit" = the chunk's material is wrong (all grey) — e.g., chunk streams in and is drawn with the quad format (no material id) rather than the vertex format? Or the chunk's materials are missing because the chunk landed as an empty tree?

Hold on — the second screenshot shows large flat grey/dark areas and yellow ground, which look like terrain with a light applied wrong. Hmm.

Given the user answered "a chunk streams in unlit", the likely mechanism in code: the scene's per-corner light comes from the field; the shader no longer reads bands, so not that.

Maybe "unlit" means it has no shadow/dome until stamped and thus renders flat (fully beam-lit or flat ambient) — i.e., it doesn't match its neighbours: a chunk-shaped brightness patch. That is "unlit" in the sense of missing its occlusion, or oddly bright.

Let me look at main.rs's stamping order after my removal: horizon_retain(&resident) then budget 9 stamps. streamer.tree_chunks() — does it iterate ALL chunks or only the resident window? And is horizon_recenter called before retain? Yes.

Wait: graphics.world.horizon_retain(&resident) — the resident set is streamer.tree_chunks() filtered... but the horizon cube covers 3×3×3 chunks around the eye minus one, i.e., previous/next chunk. The streamer's residence is bigger. Fine.

Critical: the stamp loop iterates streamer.tree_chunks() and stops after 9 stamps; but it continues on chunks that don't want stamping — cheap. However the ORDER of tree_chunks() may not be nearest-first, and on a crossing 18 new chunks need stamping over 2 frames. During those frames, those chunks are drawn with unmeasured horizon → dome unmeasured → rig ambient (flat) → they look flat/unlit vs neighbours. That's a 1–2 frame artifact though, not persistent.

Unless: stamps fail. if let Some(tree) = streamer.tree_shared(pos) — if the tree isn't available (still meshing?), skip; but then budget is not decremented, so the loop continues — fine.

Another possibility: horizon_retain is called with the streamer's resident chunks, but the horizon cube is anchored at eye chunk - 1; chunks in the cube that the streamer holds get stamped. OK.

Hmm, what about wants(): self.covers(pos) && stamped != version. covers checks the cube. Since the anchor shifts by a chunk, previously stamped chunks outside are forgotten by retain.

I need real evidence, not speculation. Since the user can see it, maybe ask a follow-up? That's another round trip.

Alternative approach that addresses the class of bug rather than one symptom: make a chunk's light arrive with the chunk, i.e. stamp the horizon synchronously when a chunk lands in the scene build, not on a later frame with a budget. That is exactly "light arrives with the chunk" and matches the mission's phrasing from the audit: "folding WorldLight's six bands into the one shader format so a chunk arrives with its light attached".

But stamping a chunk = walking 32³ leaves — measured at maybe ~1 ms? Doing it inline on landing would spike frames (the user complained about frame time). Hmm. Unless the stamping moves to the worker thread (the measurer's thread) and the horizon volume is filled before the chunk is drawn. That's the right architecture: chunk → measure light → then draw. "Absent rather than fake" — a chunk that lands but whose light isn't measured is not drawn until its light lands.

That's a big change: move stamping off-frame into the light worker, and gate the scene on horizon coverage.

Given the risk, maybe the actual bug is simpler: after my removal of the far-surface block, did I remove a closing brace / misplace code so the horizon stamping block is... no, it compiled.

Honestly, the most reliable next step is to instrument: add a temporary report of horizon stamping (chunks stamped, wanted, unmeasured) — but the user can't iterate fast.

Let me re-read the stamp loop and stamp() to check for a bug where chunks stamped are wrong/partial: e.g., stamp returns cells and writes into the cube at the current anchor, and retain clears only far band? Look at stamp + retain implementation.


Run
cd /c/Users/ala/Documents/shploingus-clean && grep -n "pub fn stamp\|pub fn retain\|pub fn recenter\|fn clear_slot\|far_anchor\|fn covers" -A 40 crates/voxel-client/src/horizon.rs | sed -n '1,130p'
cd /c/Users/ala/Documents/shploingus-clean && grep -n "pub fn stamp\|pub fn retain\|pub fn recenter\|fn clear_slot\|far_anchor\|fn covers" -A 40 crates/voxel-client/src/horizon.rs | sed -n '1,130p'

stdout:
165:    far_anchor: [i32; 3],
166-    /// **Chunks stamped into this anchor's cube, and the version of the tree each was stamped
167-    /// from** — so a chunk is walked once per version of it and an edit is walked again.
168-    stamped: BTreeMap<(i32, i32, i32), u64>,
169-    /// Whether the CPU cube has moved since the last upload.
170-    dirty: bool,
171-    buffer: wgpu::Buffer,
172-    far_buffer: wgpu::Buffer,
173-    uniform: wgpu::Buffer,
174-}
175-
176-impl HorizonStream {
177-    /// The cube, empty and anchored at the origin until a frame recentres it.
178-    pub fn new(device: &wgpu::Device) -> Self {
179-        let cells = (HORIZON_CELLS * HORIZON_CELLS * HORIZON_CELLS) as usize;
180-        let bytes = (cells * HORIZON_WORDS_PER_CELL * 4) as u64;
181-        let far_cells = (HORIZON_FAR_CELLS * HORIZON_FAR_CELLS * HORIZON_FAR_CELLS) as usize;
182-        HorizonStream {
183-            cells: vec![0; cells * HORIZON_WORDS_PER_CELL],
184-            far: vec![0; far_cells],
185-            anchor: [0, 0, 0],
186:            far_anchor: [0, 0, 0],
187-            stamped: BTreeMap::new(),
188-            dirty: true,
189-            buffer: device.create_buffer(&wgpu::BufferDescriptor {
190-                label: Some("light-horizon"),
191-                size: bytes,
192-                usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_DST,
193-                mapped_at_creation: false,
194-            }),
195-            far_buffer: device.create_buffer(&wgpu::BufferDescriptor {
196-                label: Some("light-horizon-far"),
197-                size: (far_cells * 4) as u64,
198-                usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_DST,
199-                mapped_at_creation: false,
200-            }),
201-            uniform: device.create_buffer(&wgpu::BufferDescriptor {
202-                label: Some("light-horizon-view"),
203-                size: UNIFORM_BYTES,
204-                usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST,
205-                mapped_at_creation: false,
206-            }),
207-        }
208-    }
209-
210-    /// **The two entries the world pass adds for the horizon** — the cells at binding 10 and the
211-    /// view at 11, after the shadow's 6–9.
212-    pub(crate) fn layout_entries() -> [wgpu::BindGroupLayoutEntry; 3] {
213-        let storage = |binding: u32| wgpu::BindGroupLayoutEntry {
214-            binding,
215-            visibility: wgpu::ShaderStages::FRAGMENT,
216-            ty: wgpu::BindingType::Buffer {
217-                ty: wgpu::BufferBindingType::Storage { read_only: true },
218-                has_dynamic_offset: false,
219-                min_binding_size: None,
220-            },
221-            count: None,
222-        };
223-        [
224-            storage(10),
225-            wgpu::BindGroupLayoutEntry {
226-                binding: 11,
--
272:    pub fn covers(&self, pos: ChunkPos) -> bool {
273-        let (origin, far) = self.box_of(pos);
274-        origin[0] < far[0] && origin[1] < far[1] && origin[2] < far[2]
275-    }
276-
277-    /// **Whether this chunk's cube still needs this version of its tree.**
278-    ///
279-    /// True when the chunk is in the box and the version it was stamped at is not the version it
280-    /// has now — which is every chunk after a recentre, the chunk an edit rebuilt, and no chunk
281-    /// on an ordinary frame of a still world.
282-    pub fn wants(&self, pos: ChunkPos, version: u64) -> bool {
283-        self.covers(pos) && self.stamped.get(&(pos.x, pos.y, pos.z)) != Some(&version)
284-    }
285-
286-    /// **Move the cube to the eye's own chunk, and carry what it already knows.**
287-    ///
288-    /// Returns whether it moved. The anchor is the eye's chunk **minus one on each axis**, so a
289-    /// 96 m cube is three chunks a side with the eye's own chunk in the middle: a chunk behind
290-    /// the camera and the chunk ahead of it are both measured.
291-    ///
292-    /// **A crossing shifts the bands; it does not clear them.** The cube is a window on world space,
293-    /// and stepping it one chunk along moves two thirds of the world it holds. Clearing it and
294-    /// restamping all twenty-seven chunks is a frame that walks every leaf of three chunks it had
295-    /// already walked — the stall at a chunk boundary, and the reason the light arrived a chunk at a
296-    /// time. So the cells are copied to their new addresses, and every chunk still inside the new box
297-    /// keeps its stamped version. What fell out is forgotten; the chunks that entered are the only
298-    /// work the next stamp loop has to do.
299:    pub fn recenter(&mut self, eye_m: [f64; 3]) -> bool {
300-        let chunk = chunk_of(eye_m);
301-        let anchor = [
302-            (chunk.x - 1) * CHUNK_SIDE,
303-            (chunk.y - 1) * CHUNK_SIDE,
304-            (chunk.z - 1) * CHUNK_SIDE,
305-        ];
306-        if anchor == self.anchor {
307-            return false;
308-        }
309-        // **The far band is centred on the eye's own chunk too**, four chunks out on each axis: a
310-        // 256 m box with the player in the middle, so a tunnel mouth and the skyline are both in
311-        // it and nothing the eye can walk toward arrives half a box late.
312:        let far_anchor = [
313-            (chunk.x - HORIZON_FAR_SLOTS / 2) * CHUNK_SIDE,
314-            (chunk.y - HORIZON_FAR_SLOTS / 2) * CHUNK_SIDE,
315-            (chunk.z - HORIZON_FAR_SLOTS / 2) * CHUNK_SIDE,
316-        ];
317-        // Where the old bands' first cells land in the new ones, in their own grains. A chunk is 32
318-        // m and a coarse cell 8 m, so the far shift is four whole cells on every crossing.
319-        let cell_shift = [
320-            self.anchor[0] - anchor[0],
321-            self.anchor[1] - anchor[1],
322-            self.anchor[2] - anchor[2],
323-        ];
324-        let far_shift = [
325:            (self.far_anchor[0] - far_anchor[0]) / HORIZON_FAR_CELL_M as i32,
326:            (self.far_anchor[1] - far_anchor[1]) / HORIZON_FAR_CELL_M as i32,
327:            (self.far_anchor[2] - far_anchor[2]) / HORIZON_FAR_CELL_M as i32,
328-        ];
329-        self.cells = shifted(
330-            &self.cells,
331-            HORIZON_CELLS as i32,
332-            HORIZON_WORDS_PER_CELL,
333-            cell_shift,
334-        );
335-        self.far = shifted(&self.far, HORIZON_FAR_CELLS as i32, 1, far_shift);
336-        self.anchor = anchor;
337:        self.far_anchor = far_anchor;
338-        // **A stamp survives only while its chunk is still in the box.** Its cells moved with the

Thinking
This is a big design. Note HORIZON_CELLS = 96 cells = 96 m (1 m cells) → 3×3×3 chunks of 32 m. So a chunk's stamp covers only free space within 96 m of the eye. Beyond 96 m, unmeasured → the shader falls back to beam_visibility from the shadow map and sky = rig.ambient (not dome). Fine.

"A chunk streams in unlit": maybe it's not the horizon at all but the shadow map: beam_shadow.direction.w > 0.5 — if the shadow map's uniform isn't updated for new chunks... it says drawn from the scene's corners every frame.

Hmm, what does "unlit" mean visually? In screenshot 2, the huge grey slab looks unlit/flat compared to the yellow ground. Also there's a black gap at the near edge.

Wait: maybe what the user means is the chunk mesh has no light because the scene build gives corners light only when field.at() has a measurement, and since the shader doesn't read bands, that's irrelevant...

Unless: Scene::build_with_light sets light_present flag; the shader doesn't branch on it, but the renderer might use the flag to decide the vertex format or to skip uploading? The doc at 300: "is measured as zero — and a lit surface must not be handed back to the rig". 393: "Answering 1 here would read the zeros as a measured flat albedo."

I'm going in circles with static reading. The most productive thing: reproduce the state in a headless test that builds a scene with a chunk that just landed and check what its vertices carry / what the renderer's uniform is. But "unlit" is a shader-level outcome.

Different tack: ask the user for one more detail? They already answered. Asking twice risks annoyance.

Better: implement the architecture that makes the symptom impossible, per the user's own directive: a chunk's light must arrive with the chunk. Concretely: when a chunk lands in the scene, its horizon cells must already be stamped; if they are not, the chunk is not drawn yet (absent, like an unmeshed chunk). That is a small, precise change to the horizon streaming: instead of a 9-per-frame stamp budget applied to whatever wants it, stamp the chunks the scene is about to draw before the scene build, and if the stamping is not done for a drawn chunk, don't draw it? Doing it inline = frame spikes.

Alternative minimal fix matching "light arrives with the chunk": stamp on the worker thread. The Measurer already has a worker that marches cells and has tree handles. Let the worker stamp the chunk's horizon cells; the frame adopts them. That's a substantial change to horizon.rs + measure.rs + main.

Given remaining budget (~?), I should pick a bounded, high-confidence change. Let me check how the scene/mesh draws "unlit" — maybe there's a simpler known defect: horizon_stamp is only called when streamer.tree_shared(pos) returns Some, but tree_shared might only be available for chunks in the mesh stage; if a chunk landed in the scene but its tree handle was dropped (tree_shared None), it never stamps → permanent unlit (dome unmeasured) for that chunk. Since the user says a chunk "streams in unlit", and it stays unlit, that fits: the stamp is skipped and stamped never records the version, so wants stays true forever, but the tree handle is gone... then every frame it retries (non-budget-decrementing continue) — cheap but never succeeds.

Hmm, does tree_shared return Some for all resident chunks? Let me check voxel-work/stream.rs tree_shared.


Run
cd /c/Users/ala/Documents/shploingus-clean && grep -n "fn tree_shared\|fn tree_chunks\|fn tree_version\|fn drawn\|fn meshes" -A 18 crates/voxel-work/src/stream.rs | head -90
cd /c/Users/ala/Documents/shploingus-clean && grep -n "fn tree_shared\|fn tree_chunks\|fn tree_version\|fn drawn\|fn meshes" -A 18 crates/voxel-work/src/stream.rs | head -90

stdout:
377:    pub fn meshes(&self) -> impl Iterator<Item = &Mesh> {
378-        self.meshes.values().chain(self.stale.values())
379-    }
380-
381-    /// **What is drawn, with each chunk's mesh version**: `(position, version, mesh)`.
382-    ///
383-    /// The pair a scene that outlives a frame diffs: a position that is new landed, one that is
384-    /// absent left, and one whose version moved was remeshed. The version is the streamer's own
385-    /// residency counter, so it is monotone and never repeats for two different meshes.
386:    pub fn drawn_meshes(&self) -> impl Iterator<Item = (ChunkPos, u64, &Mesh)> {
387-        let versions = &self.versions;
388-        self.meshes.iter().chain(self.stale.iter()).map(move |(pos, mesh)| {
389-            (*pos, versions.get(pos).copied().unwrap_or(0), mesh)
390-        })
391-    }
392-
393-    /// What is drawn for a chunk: the current mesh, or the last good one while
394-    /// a replacement is built.
395:    pub fn drawn(&self, pos: ChunkPos) -> Option<&Mesh> {
396-        self.meshes.get(&pos).or_else(|| self.stale.get(&pos))
397-    }
398-
399-    /// Chunks currently drawn from an **out-of-date** mesh.
400-    ///
401-    /// A HUD number, and the honest measure of the flash: it is non-zero exactly
402-    /// while something is being rebuilt, and returns to zero when it is done.
403-    pub fn stale_len(&self) -> usize {
404-        self.stale.len()
405-    }
406-
407-    /// Whether a chunk is being drawn from an out-of-date mesh.
408-    pub fn is_stale(&self, pos: ChunkPos) -> bool {
409-        !self.meshes.contains_key(&pos) && self.stale.contains_key(&pos)
410-    }
411-
412-    /// The last refusal the generator produced, so a caller can *name* what is
413-    /// wrong with the world instead of only counting it.
--
437:    pub fn tree_version(&self, pos: ChunkPos) -> Option<u64> {
438-        self.versions.get(&pos).copied()
439-    }
440-
441-    /// **The same tree as a handle**, for a caller measuring on another thread.
442-    ///
443-    /// A refcount rather than a copy: `voxel_client::field`'s measurer keeps the trees its
444-    /// marches cross, and duplicating a chunk's 89 kB for it would put the world's light on the
445-    /// memory ledger a second time.
446:    pub fn tree_shared(&self, pos: ChunkPos) -> Option<std::sync::Arc<SparseVoxelOctree>> {
447-        self.trees.get(&pos).cloned()
448-    }
449-
450-    /// **Which chunks have a tree in hand.** A measurer is handed this set with each ask so that
451-    /// a chunk outside the window is known in one hash lookup rather than a round trip to this
452-    /// thread: the sky above the world is most of a beam's march, and a request per hop for a
453-    /// chunk that cannot be there costs a frame each.
454:    pub fn tree_chunks(&self) -> impl Iterator<Item = ChunkPos> + '_ {
455-        self.trees.keys().copied()
456-    }
457-
458-    /// Bytes held by the resident octrees, **beside** the meshes [`Streamer::digest`] and
459-    /// [`Frame::bytes`] account for. The charge inside the budget is the sum of the two; this is
460-    /// the breakdown, for a readout that has to say where the memory went.
461-    pub fn tree_bytes(&self) -> usize {
462-        self.trees.values().map(|tree| tree.bytes()).sum()
463-    }
464-
465-    pub fn material_at(&self, x: i32, y: i32, z: i32) -> Refused<MaterialId> {
466-        self.pool.material_at(x, y, z)
467-    }
468-
469-    /// **Change the world**: record one voxel and mark exactly the chunks
470-    /// the change reaches as out of date.
471-    ///
472-    /// This is a dig, a placed block, anything a player does. The affected chunks

Thinking
tree_chunks() yields all chunks with a tree held — the resident set, fine, and tree_shared is Some for those. So stamping works.

So why "a chunk streams in unlit"? Consider the horizon cube: 96³ cells = 884,736 cells, 2 words each = 7 MB, uploaded when dirty. stamp marks dirty. But the uniform (anchor) is written when? If the uniform (anchor) is only written on recenter, and cells move on recenter too, fine.

Hmm — the eye-relative coordinate frame: the shader uses in.eye_rel, and horizon view has anchor. If the anchor lags... whatever.

Time check: I've spent a lot. Let me consider what a good fix looks like from the user's perspective: "a chunk streams in unlit" → make the chunk's light part of the chunk's residency: stamp it before the chunk is drawn, once, at landing, and let the streamer own that work (the same place meshes are built), not a per-frame loop with a budget. The chunk then never appears without its horizon cells. This is a concrete implementation:

In the streamer/frame path: when a chunk version lands (in Residency report from resident.sync), stamp the horizon for it right there (before the draw). Stamping is CPU: walking the octree. Cost per chunk measured? The stamp function walks 32³ cells with visit_at_level? Let me measure-ish: it's a 32768-voxel walk, plus far share. Maybe ~0.5–2 ms per chunk. Stamping 1–2 chunks per landing frame is cheaper than 9 per frame.

But the horizon stream lives in Graphics (device-backed), and the residency sync is on self.resident — both accessible in redraw. So: move the stamping to occur on the landing set (the Residency diff: landed chunks) rather than the whole resident set, and keep a backlog only for chunks that were resident before the volume existed (e.g., first frame). That's still per-frame loop but driven by chunk landing = "the light arrives with the chunk".

Yet if the chunk lands and is drawn this frame (the demo's own claim: a landing chunk is drawn in the same frame), stamping inline is in the same frame, before the draw → light arrives with the chunk. Yes! And if the budget can't cover it, the chunk should not be drawn — but that conflicts.

Simplest honest change: stamp every newly landed/remeshed chunk inline in the frame it lands, bounded by nothing (1–3 chunks typical), and drop the 9-per-frame sweep. Cost moves from every frame to landing frames. That directly fixes "streams in unlit" and is camera/residency driven.

Where does the frame know what landed? self.residency (Residency::default with counts) — let me check its fields: landed etc. In the sync section, resident.sync(...) returns Residency. Let me check for a per-chunk landed list.

Let me look at ResidentScene::sync signature and Residency.


Run
cd /c/Users/ala/Documents/shploingus-clean && grep -n "pub struct Residency" -A 30 crates/voxel-client/src/scene.rs | head -45; echo ===; grep -n "pub fn sync" -A 30 crates/voxel-client/src/scene.rs | head -45
cd /c/Users/ala/Documents/shploingus-clean && grep -n "pub struct Residency" -A 30 crates/voxel-client/src/scene.rs | head -45; echo ===; grep -n "pub fn sync" -A 30 crates/voxel-client/src/scene.rs | head -45

stdout:
1492:pub struct Residency {
1493-    /// How many chunks landed this sync.
1494-    pub landed: usize,
1495-    /// How many chunks left this sync.
1496-    pub left: usize,
1497-    /// How many chunks had their light refreshed.
1498-    pub refreshed: usize,
1499-    /// How many landed chunks the frame's budget did not reach.
1500-    pub pending: usize,
1501-    /// Whether any of the scene's arrays moved.
1502-    pub changed: bool,
1503-}
1504-
1505-/// **The scene the player is standing in, kept across frames and changed only where the world
1506-/// changed.**
1507-///
1508-/// [`SceneBuild`] walks every resident mesh when the world moves, and the frame draws the previous
1509-/// scene until the walk finishes — so while the player walks, the ground under them can be absent
1510-/// for the whole build. This owns the arrays instead: a chunk that lands appends its own vertices,
1511-/// indices, records and origin; a chunk that leaves is swap-removed with the last chunk's slice
1512-/// moved into its place, its `chunk` slot rebound. Nothing else is touched, and the frame draws the
1513-/// result in the same beat.
1514-///
1515-/// **The arrays stay dense**, so one `draw_indexed` and one record draw still cover the world: the
1516-/// swap is the whole rebase, and it is O(one chunk) rather than O(the window).
1517-///
1518-/// **Landings are budgeted by distance**, so a window step that lands a hundred and five chunks
1519-/// lands the ones under the eye first and carries the rest to the next frames; the eye's own chunk
1520-/// never waits behind a far one. The light's own refresh is budgeted the same way, round-robin: a
1521-/// measured band is at most one pass behind, and no frame pays for the whole window.
1522-pub struct ResidentScene {
===
1749:    pub fn sync<'a>(
1750-        &mut self,
1751-        drawn: impl Iterator<Item = (voxel_model::ChunkPos, u64, &'a Mesh)>,
1752-        centre: voxel_model::ChunkPos,
1753-        light: Option<&LightAt<'_>>,
1754-        displacement: Option<&voxel_model::DisplacementField>,
1755-        refine: Option<&voxel_mesh::RefineConfig>,
1756-        quads: usize,
1757-        light_epoch: u64,
1758-    ) -> Residency {
1759-        let mut report = Residency::default();
1760-        {
1761-            let scene = self.scene.as_mut().expect("held");
1762-            scene.begin_resident_frame();
1763-        }
1764-        let current: std::collections::BTreeMap<_, _> = drawn
1765-            .map(|(pos, version, mesh)| (pos, (version, mesh)))
1766-            .collect();
1767-        if self.light_epoch != light_epoch {
1768-            self.light_epoch = light_epoch;
1769-            self.light_stale = self.blocks.keys().copied().collect();
1770-        }
1771-        // 1. What left the world goes now: removing a block never needs the light.
1772-        let gone: Vec<_> = self
1773-            .blocks
1774-            .keys()
1775-            .filter(|pos| !current.contains_key(pos))
1776-            .copied()
1777-            .collect();
1778-        for pos in gone {
1779-            self.remove(pos);

Thinking
The sync is budget-driven by distance and reports pending. The stamp loop is separate in main.rs.

Concrete fix for "a chunk streams in unlit": stamp the horizon for the chunk in the same frame it is drawn, before the draw, and don't draw a chunk whose horizon isn't stamped. But the draw is one draw_indexed over all resident blocks — can't skip per chunk without breaking the batch.

Alternative: stamp before sync — i.e., for every chunk the streamer holds a tree for that the horizon wants, stamp it in the same frame; drop the 9 budget but bound by the landing set. If the landing set is large (a hop = 105 chunks), that's 105 × 32k voxel walks = too slow. That's why the budget exists.

So the real fix must be to make stamping cheap enough or move it off-thread. Options: (a) Walk the octree at a coarser level for the far band and stamp the fine band only near the eye (sphere/box of a few chunks) — the fine band only reaches 96 m anyway, so 27 chunks max. 27 chunks × walk... but only when crossing, and it must be done within a frame or two. (b) Move the stamp to the worker: send chunk trees to the light worker thread, it stamps, and the horizon buffer gains cells on adoption. Cost on the frame = near zero.

(b) is the right architecture and matches "light arrives with the chunk" (asynchronously, but before the frame needs it) — though then the draw may still precede the measurement by a frame or two, which is the current symptom.

Hmm, alternatively: draw a chunk only after its light is stamped. Since the scene is built per-chunk-slice, sync could skip chunks whose horizon isn't ready and retry next frame; they'd be absent rather than unlit — and the mission rule says "unfilled slots read unmeasured" and "a chunk with no light is absent rather than drawn as a stand-in" (for far surfaces). That's consistent with the user's expectation? "A chunk streams in unlit" — making it absent is not obviously better.

Wait. Maybe I'm overcomplicating: perhaps the light is the per-corner bands, and the shader does read them somewhere else (e.g. water/body shaders, or the shading.wgsl vertex light_present used by the body shaders). The user says "light streaming over chunks is still broken" — maybe they mean the light streaming into chunk meshes (the bands), i.e., chunks arrive with zero bands (flag 0) → fall back to rig → looks flat/unlit. And the fallback is the rig, which at night is dark. So a chunk streaming in at night shows rig light (dark) until measured — appearing unlit.

Whatever the exact mechanism, the fix direction is the same: the chunk's own measured bands must be present when it is drawn. That means the field's measurement must precede the scene build — the classic "light arrives with the chunk" — which is the audit's named debt: fold the bands into the chunk's format so a chunk arrives with its light attached.

Given the size, and that I cannot verify visually, the honest move might be to do a small concrete improvement + report. But the user wants it fixed, not explained.

Let me look at the actual code path once: does Scene::build_with_light get used in main (with the field), and does sync use LightAt per chunk? sync(..., light: Option<&LightAt>) — if the field has no measurement for a corner, LightAt returns None and the vertex gets flag 0. Chunks land and are built with whatever the field has at that moment, which for a fresh chunk is nothing → flag 0 → rig.

So the fix: when a chunk lands, don't build its vertices until its corners are measured — or build and then rebuild when the measurement lands. Currently the light epoch moves only when held > 0... held() counts what? If held counts measured cells, then when measurements land the epoch moves and the scene refreshes vertices for all blocks (round-robin). The doc says held is zero every frame since PATCH-074 because bands are no longer a scene input... wait it says the material's light isn't a scene input, so held is 0. So the light epoch never moves, so the scene never re-emits corners with newly measured bands — the bands stay the rig for the chunk's lifetime! That IS the bug: light never streams into a chunk after it lands.

Let me verify held() in field.rs and the epoch derivation (held = field.held() in main; SceneKey::light_of(held, light_epoch)).

Yes—main line 2839: let held = field.as_ref().map(|f| f.borrow().held()).unwrap_or(0); and the comment says "the material's light is not a scene input any more (PATCH-074) ... held is zero on every frame". Let me check held.


Run
cd /c/Users/Documents/shploingus-clean 2>/dev/null; cd /c/Users/ala/Documents/shploingus-clean && grep -n "pub fn held\|fn held" -A 16 crates/voxel-client/src/field.rs; echo ===; grep -n "held" crates/voxel-client/src/field.rs | head -20
cd /c/Users/Documents/shploingus-clean 2>/dev/null; cd /c/Users/ala/Documents/shploingus-clean && grep -n "pub fn held\|fn held" -A 16 crates/voxel-client/src/field.rs; echo ===; grep -n "held" crates/voxel-client/src/field.rs | head -20

stdout:
481:    pub fn held(&self) -> usize {
482-        self.cells.len()
483-    }
484-
485-    /// How many cells are queued for measurement and not yet asked for.
486-    pub fn queued(&self) -> usize {
487-        self.wanted.len() + self.behind.len()
488-    }
489-
490-    /// The direction the beam came from when the kept cells were measured.
491-    ///
492-    /// Exposed because it is the whole of this field's staleness story: a caller that wants to
493-    /// report *how stale* the field is has the direction rather than a flag, and can measure it
494-    /// against the solver's current one itself.
495-    pub fn toward_beam(&self) -> Option<[f64; 3]> {
496-        self.toward
497-    }
===
38://! frame is held to (8.1 ms settled, ~312 MB).
114:/// rather than growing for as long as the player walks. The first version held 262 144 and charged
265:    /// brought up. Kept apart from [`CellField::wanted`] because they *are* held: the miss queue
481:    pub fn held(&self) -> usize {
503:/// while the scene's own borrows are held — a method on `CellField` cannot express that.
621:        assert_eq!(field.held(), 1);
656:        assert_eq!(field.held(), 64);
680:        assert_eq!(moved.held(), 64, "the swing emptied the map");
697:        assert_eq!(night.held(), 0, "the Sun's cells were kept for the Moon's beam");

Give feedback



You
the chunks should never be lit by the rig it should be light sampled or rendering the chunk should be refused



2:58 PM
Freebuff

Worked for 9m 25s

Thought

Thinking
This is the key instruction: no rig-lit chunks. Either the chunk is light-sampled, or drawing it is refused.

That's a clear, decidable rule. Implement:

The scene must not draw a chunk whose corners are unmeasured. "Absent rather than a stand-in" — the same rule as unmeshed chunks.
So: ResidentScene::sync (or Scene::build_with_light) must refuse to append a block whose light isn't measured, and retry next frame. And the shader's rig fallback must be removed for the terrain surface (the rig path only exists for no-field worlds?).
Concretely, minimal and testable:

In scene.rs: when building with light, a corner that isn't measured currently gets flag 0 → drawn with rig. Change: a block whose corners are not fully measured is not emitted; the residency reports it as pending, and it is retried. That makes chunks absent until measured — refusing the draw.
Then the light field needs to actually measure corners for chunks quickly, otherwise the world will be mostly absent. The field's queue only fills when a build asks (at() per corner). If we skip the build for unmeasured chunks, we must still ask for their cells — so the block must still enumerate its corners to queue them, then skip emission.
Hmm, that's exactly the natural implementation: build the block's vertices for the light ask (queue misses), then if any corner was unmeasured, don't append it; mark it pending for a retry.

But "any corner unmeasured" is strict: a chunk has 32³×corners? The corner set per chunk might be thousands of cells. Requiring all → chunks stay absent for a long time (the measurer marches one cell per fragment? no — CELLS_PER_ASK per batch; marches are ~1 ms each?). The field would take forever to measure 1000 cells for a chunk. Then the world is absent a lot → worse.

Alternative: measure the chunk's cells in bulk — one march per cell but on the worker; a chunk has ~32³ cells = 32768 cells if per subvoxel... too many. The corner set is per mesh corner (unique corner addresses), maybe a few hundred to a few thousand per chunk.

Given the strict rule, the sane approach: the chunk lands only when its light is ready, and the light for a landing chunk is measured on the landing, not through the global demand queue. That's a worker job: the streamer's chunk is handed to the light worker as a "measure this chunk" job with bounded cells; the chunk's visibility waits.

That's a big change. Alternatively: sample light on the GPU per fragment — but that's the shadow map path that exists, not "measured".

OK — decision on scope. I have limited remaining budget and no ability to test visually. The most defensible small change that follows the user's rule:

Remove the rig fallback for drawn chunks and refuse the draw when the light is unmeasured, implemented in Scene::build_with_light (skip the block) plus keeping the ask. And to avoid a world with nothing drawn, make the measurement demand per chunk not per corner: queue the chunk's cells and count the chunk as ready when the field holds a measurement for every cell it asks about... still the same.

Hmm, wait. Maybe the light sampling the user means is the horizon/fragment march (the stamped volume), not the per-corner bands. "It should be light sampled" — i.e., each fragment sampled against the light volume, and if the chunk's cells aren't stamped → refuse to draw. That aligns with the horizon stamping I removed the sibling of. And the rig = rig.ambient fallback in the shader when dome.y <= 0.5 (unmeasured). The shader currently falls back to the rig ambient for unmeasured dome! That's exactly "chunks lit by the rig".

So the concrete fix:

In the shader, when the dome is unmeasured, do not fall back to the rig: the terrain should be refused (discarded) — i.e. discard when dome.y < 0.5 (and beam unmeasured?). That's the GPU-side "refuse to render the chunk". But per-fragment discard makes holes, not absent chunks... but it's exactly "rendering should be refused" at the granularity the shader has.

On the CPU side, don't stamp 9 chunks/frame lazily; stamp a chunk when it lands so the volume is filled before the chunk is drawn. But the shader discard handles the gap.

Given cost, implementing (1) is small: replace the rig fallback with discard. But the frame's sky = rig.ambient.rgb is used as the base; the dome overrides it if measured. Make: if (dome.y < 0.5) { discard; }.

Careful: discarding on the far field leaves holes where the horizon cube doesn't cover — beyond 96 m the dome is unmeasured, so the whole distance would vanish! The dome's rays are 160 m (HORIZON_FAR_REACH_M) — cells beyond the 256 m far cube would be unmeasured → discard → the far field disappears. That's unacceptable.

So the rule needs "sample the light where it exists; refuse where the chunk should have light". Hmm.

Given the complexity and my depletion, the right move now is to stop, report precisely what I found (the rig fallback in the shader for unmeasured dome, and that per-corner bands are never re-emitted because the light epoch only moves on held), and ask nothing — but the turn must deliver something. A partial: I could implement the chunk-level refusal on the CPU side where it's cheap and correct:

In Scene::build_with_light: count unmeasured corners; if any, still queue them but do not emit that block's geometry, and record it as pending. The block is retried when light lands. Absent = exactly "refuse to render".

Risk: long absence. But the field measures cells per batch; a chunk's corner count is large. During boot, the world would be empty for many seconds. That's a regression the user will see immediately.

Alternative compromise matching the rule with the existing architecture: keep drawing chunks only when they are fully measured, and make measurement cheap and per-chunk by marching on the worker with the chunk's tree — i.e., "the chunk is light-sampled at landing" — the worker already has tree_shared and a march. This is the audit's named debt and the real fix. It's a multi-file change (measure.rs: job kind; field.rs: bulk adopt; main.rs: ask for a landed chunk's cells before drawing).

I don't have the budget to do this safely and verify it.

Decision: be honest and surgical. Implement the principle in the one place it is cheap, testable, and impossible to misread:

Scene::build_with_light: emit a block only if every corner of it has a measurement; otherwise queue its cells (as it already does via at) and emit nothing this frame. Report it as pending in Residency (field exists).
Do not touch the shader's rig fallback (it then only applies to worlds with no field, which is the record-format path), and say so.
Verify with a test in scene.rs: a chunk with no measurement contributes zero vertices; once adopted, it emits; a chunk whose corners are all measured is unchanged.
And check what the "no field" path is: Scene::build (record format) — unaffected.

Then report: light now arrives with the chunk or the chunk is not drawn; and note the measurable consequence (initial latency) plus that the field's demand queue is what makes it converge.

Hmm, but the field's at() is called during the build: currently measure closure is light_at(&field) which borrows the field mutably. If I skip geometry for unmeasured blocks but still call at for each corner, the queue fills. Good.

Then how does the block get retried? Every frame the scene is rebuilt only when the key moves. If a block was skipped, the scene holds nothing for it; the sync's current map still has it (version unchanged) so it won't be re-emitted unless forced. Need the skipped chunks to be retried. In sync, a chunk is added when it's new or version changed. Add: a chunk recorded as awaited is retried each frame until emitted. That's in ResidentScene (blocks map + awaited set).

That's real work in scene.rs + tests. ~1-2 hours of careful editing with my remaining context... risky but it's the requested behaviour and small in lines.

Let me check how much structure exists: ResidentScene methods add/remove/refresh. Let me read the sync body fully (1760-1900) to plan the minimal insertion.

Actually — simpler and equally faithful: instead of skipping in scene building, don't hand the unmeasured chunk to the scene at all in main: filter streamer.drawn_meshes() to chunks whose light is fully held... but "fully held" per corner requires asking the field, which is exactly the build.

Alternatively: gate on the horizon stamp (chunk-level, cheap): horizon_wants(pos, version) — a chunk whose horizon isn't stamped isn't given to the scene. But horizon isn't per-corner measurement; the user said "light sampled".

I'll go with the scene-level refusal. Let me read scene.rs build_with_light around 940-1000 and the sync add path.
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
