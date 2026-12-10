# VR Sculpt for Blender (prototype)

Sculpt, model, draw, paint, rig, pose, puppeteer, simulate and measure with VR controllers inside Blender's own VR session. Pure Python
extension, no Blender fork. Built and tested on **Blender 5.4.0 Alpha** with a
Meta Quest over OpenXR.

> [!WARNING]
> **Starting a VR session with Cycles as the render engine can crash the whole
> computer** (not just Blender). We are still investigating the cause. Until
> then, switch the scene's render engine to EEVEE or Workbench before you press
> **Start VR Session**, and save your work first.

![Brush rings at the controller tips, native engine](docs/overlay_native.png)

## Install

You need:

- **Blender 5.4** or newer (built and tested on the 5.4.0 Alpha daily builds).
- The bundled **VR Scene Inspection** add-on, enabled (**Edit > Preferences >
  Add-ons**, search "VR").
- A headset with a working OpenXR runtime (Meta Quest Link / Air Link, Steam
  Link or SteamVR, ...), set as the active runtime.

From a release:

1. Download `vr_sculpt-<version>.zip` from the
   [latest release](https://github.com/el-germi/blender-vr-sculpt/releases/latest).
2. In Blender: **Edit > Preferences > Get Extensions**, the drop-down at the
   top right, **Install from Disk...**, and pick the zip. Or from a terminal:

   ```bash
   blender --command extension install-file -r user_default -e vr_sculpt-<version>.zip
   ```

From source (a clone of this repository), build the zip into `dist/`, then
install it the same way:

```bash
blender --background --factory-startup --command extension build --source-dir vr_sculpt --output-dir dist
```

Then, in the 3D View: **Sidebar (N) > VR > Start VR Session**. The **VR
Authoring** panel in the same tab has the engine, brush, radius, strength, tip
offset and display options; **VR Extras** has the grid, navigation, hands
(Left Handed), camera, desktop window, passthrough and tracking settings
(including hiding the hand panel's "New here" camera button).

- Python engine: select a mesh in **Object Mode**.
- Native engine: select a mesh in **Sculpt Mode**. The desktop window needs a
  3D viewport, but it doesn't have to show the mesh (see below for why).

## Features

- **Trigger to sculpt**, pressure-sensitive. The left hand does the opposite
  (push in, deflate, ...) where that makes sense.
- **Left-handed mode**: **gear** > Handed > Left on the hand panel (or **Left
  Handed** in VR Extras) swaps the hands. The left controller sculpts, points
  and presses; the panel sits over the right hand and shows with a turn of the
  right wrist; the face buttons, stick clicks and sticks swap jobs, and the
  button hints follow. Everywhere this README says right / left, read main /
  other hand.
- **Two engines**
  - **Python brushes** (Object Mode): this add-on's own numpy brushes:
    Draw, Smooth, Grab (follows controller rotation), Inflate. X / Y / Z
    symmetry, works on moved, rotated and scaled objects.
  - **Native (experimental)** (Sculpt Mode): drives Blender's real sculpt
    brushes from the controller tip. Draw, Clay Strips, Smooth,
    Inflate/Deflate, Crease Sharp, Flatten/Contrast and Snake Hook are quick
    buttons; **More** opens the rest of Blender's essentials (54 in all), by
    its own catalogs (Add & Subtract, Contrast, Transform, Utilities, Paint,
    Simulation). The one you pick takes Snake Hook's quick button and joins
    the B cycle. The **grabbing brushes** follow your hand in 3D: Snake Hook pulls
    strands straight out of the surface and curls them (hair, horns, tendrils),
    Grab / Pull / Elastic Grab move the surface (at the brush strength, like on
    the desktop), Pose bends a limb from its root, Thumb / Nudge / Drag Cloth
    push it along. With **Dyntopo** (Blender's dynamic topology) on, strokes add
    and remove detail as they go (Snake Hook + Dyntopo grows strands with
    enough faces). Density needs Dyntopo and the Multires brushes need a
    Multires modifier; without them the stroke is refused (Blender crashes
    otherwise). Not offered: Twist, Boundary, Grab Silhouette and the cloth
    brushes that grab, which need a whole desktop stroke at once.
  - **See it lit while you sculpt**: Solid / Material / Render sit on the
    Sculpt page, and **Light** puts a shadowless light on your other hand that
    lights only the selected mesh: move it and the highlights show every dent
    and wobble. **Lines** is a paintless dent repair board instead: the selected
    mesh reflects a board of lines in your other hand, whatever its material,
    and dents and bumps bend them. Roll or slide your hand to move the lines.
    Neither is left in the file: they exist only while showing, in Sculpt mode
    during a session, and renders never see them.
- **Retopo mode**: draw new, clean low-poly topology on the surface of a
  sculpt (or any mesh) with your hands. Choosing Retopo takes the active mesh
  as the reference; the result is a mesh of its own, "<name>.retopo",
  parented to the reference and linked to it, so Retopo on the reference
  again (later, or in the file reopened) carries on with it. Everything you
  place lands on the reference's surface and snaps to the retopo vertices in
  reach. In the headset the retopo mesh is drawn over the reference: faces
  see-through (**Faces** sets how much), edges and vertices on top, open
  border edges in orange; the tip shows where it lands and what it snaps to.
  On the desktop it's a wire in front.
  - **Strip**: drag along the surface and a strip of roughly square quads
    follows, **Width** wide. Start on an open border edge (it lights up) to
    carry that strip on; it never folds back over the face it starts from.
  - **Quad**: click points on the surface. Four make a quad (the shortest
    way round, so the click order doesn't matter), three and the first again
    a triangle. The quad's last edge stays open, so two more clicks make the
    next one, and a rubber band shows what's open. Click a border edge to
    start from it, or drag it to pull a new quad out of it; drag a vertex to
    slide it along the surface, onto another to merge the two. B, the
    header's X or the left trigger in empty space ends the open quad.
  - **Relax**: brush over vertices to even out their spacing; they stay on
    the surface (border vertices slide along the border, corners stay).
  - **Tweak**: grab the vertices in reach (with falloff) and slide them
    along the surface.
  - **Left trigger**: sweep faces (and loose vertices) away. What it would
    delete is tinted red; it goes on release.
  - **Mirror X** mirrors everything across the reference's local X; vertices
    near the center line sit on it, and a strip drawn along the center line
    is centered on it.
  - **Finish** shows the retopo mesh as a mesh again, selected, in Model
    mode. The **Mesh** select carries on with another of the reference's
    retopo meshes or starts a new one; More has the reference, **New mesh**,
    **Shrinkwrap** (a Shrinkwrap modifier onto the reference) and the Relax
    strength.
  - Controls: right trigger: the tool; left trigger: delete; B: end the open
    quad, else the next tool; right stick click: next size (1, 2, 4, 8,
    16 cm); Y: next mode (Retopo comes after Sculpt).

  ![The Retopo page: Strip, Quad with a quad open, Relax with More open, the Mesh picker](docs/retopo_panels.png)
  ![Mirrored strips, a strip down the center line and an open quad on Suzanne, with each tool's tip status](docs/retopo_scene.png)
- **Brush cursor in the headset**: rings at each controller tip, colored per
  brush (blue when that hand inverts).
- **Controller models** instead of Blender's gray spheres (Blender asks
  SteamVR for a model the way SteamVR doesn't serve them): your own
  controllers' models, got from the runtime with **Get From Runtime** (VR
  Extras > View; before a session, wearing the headset with both controllers
  in hand), else Meta's Quest Pro controllers (converted by
  `tools/convert_controllers.py`). Pressed
  buttons move and light up, the stick tilts with yours, and a
  small legend beside each hand says what its buttons do right now (it shows
  when you look at that hand or hold it still; the left one fades out while
  the hand panel, which sits in the same place, is up). Settings > Hands
  switches back to Blender's.
- **Tip status** above the right controller: a slim line with the mode icon
  in the tool's color, the tool's name and its size (radius, stroke width, IK
  chain, lens), plus a one-line description for a few seconds after switching.
- **Haptics** on contact with the surface.
- One undo step per stroke (Python engine).
- **Model mode**: drag out any Add > Mesh primitive with the right trigger,
  and edit the primitive's settings afterwards. Primitives stay editable
  until you sculpt them. The **left trigger selects**: touch an object to
  select it (hold and move to move and rotate it), press in empty space to
  select nothing. The right trigger only makes things, so it never grabs
  what it starts in. The selection has bright blue corner brackets and its
  name above it; the left hand's ring is the same blue, and what it would
  select gets a yellow box.
- **Gizmo: one axis at a time.** Grabbing moves and turns an object freely;
  for exact work the selected object also has handles, taken with either
  trigger, in Model mode and on the Light and Refs tools: **arrows** move it
  along X, Y or Z, **rings** turn it around one through its origin, **cubes**
  on its own axes stretch it along one, and the white **outer ring** (facing
  you) sizes it evenly. The handles are a fixed size around the origin (9 cm
  at 1:1 scale), drawn over everything and faint until a tip comes near; the
  one under a tip turns yellow, ticks that hand, and the controller's legend
  names it ("Turn around Z"). While you hold one the others go, a guide
  shows instead (the axis line, the ring with where you started), and the
  tip status says how far: "+12.0 cm", "+45°", "×1.50 (24.0 cm)" (the new
  length along that axis). Snap to Grid moves in grid steps (onto the grid
  with world axes) and sizes in tenths; 15° steps turns in 15 degree steps.
  The row under the selection picks the handles: **Move**, **Turn**,
  **Size** (lights have no size) and **Local** (arrows and rings on the
  object's own axes instead of the world's; the size cubes always are).

  ![The gizmo row in Model, Light and Refs](docs/gizmo_panels.png)
  ![A box's gizmo, the tip on its X arrow](docs/gizmo_scene.png)
  ![A turn handle held at +40°, the amount in the tip status](docs/gizmo_drag.png)
- **Hard surface modeling** (Model mode). It's all modifiers, so primitives
  stay editable and nothing is final until you apply it:
  - **Live booleans**: set New to **Cut**, **Union** or **Intersect** and drag
    a primitive on or near the selected object. It becomes a cutter: a
    wireframe in the "VR Cutters" collection, parented to that object (it
    moves with it), with a Boolean modifier pointing at it. Grab a cutter, or
    change its size, and the cut follows live. The Manifold solver is used
    when both meshes are closed (about 13 ms for a 10k-vertex target, fast
    enough to follow a drag), Exact otherwise. The **Cuts** page switches a
    cutter's operation, applies or removes it, and on the object: hides all
    cutters (they keep cutting), Apply all, and the solver.
  - **Shading** (Finish page): **Flat**, **Smooth**, or **Auto** (smooth
    except edges sharper than an Angle slider, 30 degrees to start). It's a
    small "VR Shading" Geometry Nodes modifier, so it holds through primitive
    rebuilds and the flat faces that cutters bring into a cut.
  - **Hard and soft edges**: Mark **Hard** / **Soft** turns the trigger into
    a tool that marks the edges it touches (right hand marks, left hand
    clears; **Clear** clears with the right hand too). Hard edges stay sharp
    in Smooth and Auto, and soft edges stay smooth in Auto whatever their
    angle. It works on the object and its cutters, and a cutter's marks carry
    into the cut. Marks are edge attributes: Blender's own `sharp_edge` (Mark
    Sharp) for hard, `vrs_soft` for soft. They're drawn in blue and orange on
    the Finish page, and the edges in reach of each tip light up.
  - **Bevel**: an angle-limited Bevel with Harden Normals, Width and Segments
    sliders (the width in world units). If the object has no VR shading
    yet, the bevel turns on Auto shading, so flat faces stay flat and curved
    ones shade round.
  - **Array**: Linear (along X / Y / Z, with a Gap) or Radial (around a
    center you set at your left hand, about X / Y / Z), up to 24 copies.
  - **Solidify** with a Thickness slider (on the Shape page).
  - Our modifiers keep one order whatever order you add them in: Solidify,
    Booleans, Array, Mirror, Shading, Bevel. So cuts happen once,
    arrays and the mirror repeat them, and the bevel rounds the cut edges.
    Other modifiers stay where you put them. Duplicating an object copies
    its cutters and array; deleting it deletes them.
  - **Stack** page: every modifier on the object, ours and any added on
    the desktop, top to bottom. Each row has show / hide and **Apply**,
    which applies that modifier and the ones above it, so the mesh is what
    you saw (hidden ones above are skipped and stay). **Apply all** applies
    every one that shows. Open a row for its settings, read from the
    modifier's own properties (a Geometry Nodes modifier shows its group's
    inputs), Up / Down and Remove. Applying or removing a cut deletes its
    cutter, and a radial array's center goes with it. Our modifiers keep
    their order, so Up / Down only show where a move is allowed.
- **UV mapping** (Model mode, the **UV** page of the selected object): the
  part of UV work that is 3D, deciding where to cut and checking the result
  on the surface. Arranging islands stays on the desktop.
  - **Seams** turns the trigger into a seam tool: trace along edges with the
    right hand to mark them as seams (Blender's own, drawn red), the left
    hand clears. The tip walks from vertex to vertex and marks the shortest
    edge path between them, so a fast sweep leaves no gaps and no stray cuts
    across the line. With **Live** on (More), the mesh unwraps again when you
    let go. It works on the object and its visible cutters.
  - **Slice** cuts a whole loop at once, so a toe doesn't have to be traced all
    the way round. The hand holds a blade, the disc at the tip, along the
    controller; roll the wrist to turn it. Hold the trigger with the blade
    across the part: the loop it would cut shows in white, and it's cut when you
    let go (or pull away first, and nothing is). The plane is endless, but only
    where it crosses the mesh within the blade's reach counts: one toe, not the
    ones in line with it. Make the blade longer with **Radius** (More) to take
    them all in one go. It marks the closest edges, so a mesh with clean loops
    gets the straight loop even with your hand a little off, and a dense or
    triangulated one gets the shortest way along the plane. The cut always
    closes up or ends on the mesh's border. The off hand clears along the loop
    in the same way, following a seam that's there.
  - **Fix** is a brush for UVs that sculpting stretched or scrambled: brush
    over the bad patch and, on release, only those faces unwrap again. The
    patch's border is pinned for the unwrap, so it stays stitched to the rest
    and nothing outside it moves. A brushed whole island is unwrapped in
    place. The cost goes with the patch (about 60 ms for 50 faces on a
    32k-face mesh), not the sculpt.
  - **Tidy** is a brush for cleaning up seams once they're traced (it brings up
    the Islands view, and shares the **Radius** under More with Fix). With the
    main hand, start inside an island (it's tinted) and drag across its border:
    the faces you pass join it and the boundary moves out with you. You can
    push through a thin island, which splits it, or into its own other side,
    which closes the gap. The same goes for a cut with the island on both sides,
    like a tube's: start beside it and drag across, and it moves ahead of the
    brush while its ends stay on what they reach. With the off hand, brush over
    seams: boundaries and cuts smooth out (bumps and notches go, straight runs
    and junctions stay, and a speck of an island smaller than the brush is
    absorbed) and seams that go nowhere (amber in the Islands view) are removed.
    Those are the ones with a loose end, as far back as they reach a border or
    a boundary. A seam that does a job stays, though it has the same island on
    both sides: a tube's cut from one end to the other, or the one cut that
    opens a closed shape (a sphere's meridian, with any branches). The Seams
    tool's off hand still removes those. A tube's cut also follows the boundary
    it ends on. Seams stay on edges, so on quads a diagonal is still a
    staircase. With **Live** on the mesh unwraps when you let go. **Clear ends**
    (More) removes every seam that goes nowhere at once.
  - **Twist** turns one island's texture on the surface: touch it (the island
    in reach is tinted), hold the trigger and roll your wrist. The texture
    turns the way your hand does, for grain and fabric directions. **Snap 15°**
    (More) turns it in steps, with a tick on each.
  - **Size** gives one island more or less of the UV square: hold the trigger
    on it and raise your hand (10 cm doubles it: a finer texture there) or
    lower it. For giving the face more resolution than the underside.
  - Twist and Size preview a checker on the island as you move, and write the
    UVs when you let go. With **Repack** on (More, the default) the layout is
    then packed, so nothing overlaps; off, the rest of the layout stays where
    it is and the island can overlap it (pink past the UV square's edge). Pack
    and Even out don't turn islands on a mesh with a twisted one. A new Unwrap
    or Smart UV starts over.
  - **View**: a **Checker** on the UVs (squares should stay square and even;
    pink outside the UV square), **Stretch**, each face colored from blue
    (true to the surface) to red (twice or half the typical face's size, or
    skewed as much), or **Islands**, each island in its own color. Islands
    follow the seams while you trace or tidy them, before any unwrap, so you
    see the moment a cut closes and splits one. They're the islands the next
    unwrap will cut: once we've unwrapped a mesh only its seams count (a UV
    split without a seam is left over), and on UVs from elsewhere the UV
    splits count too, until a Tidy stroke makes seams of them. Seams with the same island on both
    sides are amber instead of red: they don't separate anything, which is
    what you want from a relief cut and not from a loop you meant to close.
    The panel counts both.
  - **Unwrap** (with the method under More: Angle, Conformal, Min Stretch),
    **Smart UV** (which also marks seams along its islands), **Pack**, and
    under More: **From sharp** (seams on edges that shade sharp, marked soft
    ones left out), **Even out** (islands scaled to their share, packed) and
    Clear seams. Seams and our UVs survive resizing a primitive.
- **Materials** (Model mode, the **Material** page of the selected object,
  the shaded-ball tab): the first material's Principled BSDF. 8 base colors
  (Hue / Saturation / Value under More), Rough and Metal, Glow (emission in
  the base color) and Glass (transmission, with EEVEE refraction), and
  presets: Plastic, Rubber, Clay, Ceramic, Metal, Chrome, Gold, Copper,
  Glass, Emissive (a preset resets what it doesn't set, so glass and glow
  don't linger). An object without one gets a new material on the first
  change; a shared material is copied first, so only this object changes
  (on a mesh other objects share, the copy goes in an object-linked slot
  and the mesh stays shared). The material's viewport display color,
  metallic and roughness follow, so Solid shading (the headset's default)
  shows it too; glass shows see-through there. The picker assigns any
  material in the file, or a new one. A painted base color (a texture) keeps
  its texture: the swatches give way.

  ![The Look sheet in Material Preview and Rendered, the Material page](docs/lookdev_panels_more.png)
- **Kit parts (kitbashing)**, in Model mode: the **Kit** button beside Add
  opens your asset libraries on the hand panel, as thumbnails by catalog.
  Choose a part and the trigger places it:
  - **Drop**: pull one out of thin air and hold it to a surface. It stands on
    it, turned to its normal (twist the controller to turn it about the
    normal), whatever Snap to Surface says.
  - **Stamp**: sweep across a surface and a copy goes down every *Spacing*,
    standing on the surface and lined up with the sweep, for rows of bolts
    and greebles. Nothing is placed in the air. The tip ring shows the
    spacing.
  - With New as **Cut** / **Union** / **Intersect** and an object selected, a
    part is a live cutter on it, sunk halfway into the surface, so vents and
    holes cut as soon as you drop them. Parts tagged `cutter` (the starter
    kit's vents) switch New as to Cut when you choose them. Stamped cutters
    make one cutter together: one Boolean however many there are.
  - **Part size** scales what you place; **B** steps to the next part in the
    catalog.
  - Where parts come from: the **Starter Kit** that ships with the add-on
    (panels, vents, bolts, pipes, greebles, made by
    `tests/make_starter_kit.py`), **My Kit**, and every asset library in
    Preferences > File Paths. Mesh objects and collections marked as assets
    are parts; a collection is placed as a collection instance. Copies of a
    part share its mesh, as with Append (Reuse Data).
  - **Add to My Kit** (the + on the Kit's header) saves the selected mesh as
    it looks (modifiers applied, its scale baked in) as a new part, with a
    thumbnail rendered in VR. A cutter is saved as a cutter part. My Kit is
    a folder in the extension's user directory: add it in Preferences > File
    Paths > Asset Libraries to see your parts in the desktop Asset Browser.

  ![The Kit sheet](docs/kit_panels.png)
  ![Kit parts dropped, stamped and cut on a box](docs/kit_scene.png)
- **Selecting doesn't nudge**: a grabbed object or bone (Model and Pose
  mode) only starts to follow once your hand moves past the Grab Threshold
  (1.5 cm), turns past 8 degrees, or holds the trigger for the Grab Delay
  (0.35 s, for small precise moves). The move counts from where your hand
  was just before, so nothing jumps. Both are in VR Extras > Grabbing.
- **Every Add > Mesh entry, including extensions.** The list is read from
  Blender's own Add > Mesh menu, so primitives that extensions add there show
  up too: with Extra Mesh Objects that's 42 entries (gears, pipe joints,
  gemstones, torus knots, rocks, ...). Their settings panels are built from
  the operators' own properties.
- **Draw mode**: freehand 3D strokes, like Gravity Sketch. Tube (round,
  never twists), Ribbon (flat, follows your wrist's roll) and **Raw** strokes
  are Blender curves (a Curves object, with the width as its radius and the
  roll as its normals) that a shared "VR Stroke" Geometry Nodes modifier
  turns into a tube or ribbon, tapers and mirrors. Raw is just the curve, for
  hair, scattering or your own node setups, and the modifier's Style changes
  any stroke between the three afterwards. *More* > Nodes (or Stroke Nodes
  in the sidebar) gives new strokes your own Geometry Nodes group instead;
  its inputs named Style, Taper, Mirror X / Y / Z or Mirror Center are set
  from the stroke. Picking a stroke to sculpt or paint turns it into the
  mesh it shows. Strokes made before 0.14 stay meshes and still edit. Note
  strokes are Blender annotations, and **Pencil**
  strokes that are real Grease Pencil: they render, take Grease Pencil
  modifiers, and go on the current frame, so with Auto Keying on (each
  unkeyed frame gets a key of its own) you can animate frame by frame from
  the timeline. They go to the active Grease Pencil object if there is one,
  else a "VR Pencil" object, one Grease Pencil material per color. Thickness
  from trigger pressure, from hand speed (fast = thin or fast = thick;
  averaged over ~0.3 s, eased up to 2 m/s, changing gradually along the
  stroke), Taper (thin tips ramping to full width over a share of the
  stroke's length), or fixed. Edit pulls part of a stroke into a new shape
  (not Pencil strokes); Erase sweeps strokes, notes and the Pencil strokes
  showing at this frame away. Mirror on X / Y / Z around the 3D cursor
  (editing one side updates the other), smoothing (below), 8 colors, and B
  to undo the last stroke.
- **Bezier curves** (Draw's **Curve** tool): place points pen-style, one
  press each; press and drag to pull the new point's handles out (the
  outgoing one follows the tip, the other mirrors it). A line from the last
  point shows the segment the next press adds. Press the first point to
  close the curve, the last one (or B, or the panel's check icon) to finish
  it. Curves are real Blender curve objects, bevelled to the Width, in the
  chosen color (both also change the curve being built). The **Edit** tool
  shows every Bezier curve's points and handles (yours or any other, in
  Object Mode): grab a point (its handles come along and turn with your
  wrist) or a handle (an aligned pair stays aligned; an auto pair becomes
  aligned), press the curve between points to insert one there without
  changing its shape, click a point to switch it between corner and smooth,
  and press a point with the other hand to delete it. Erase removes the
  curves it sweeps through (only the add-on's). The header undo / B undoes
  the last point, then the one before.
- **Smoothing, or none**: every stroke (Draw, Paint, Sculpt, weight painting,
  UV Fix, Retopo Strip and Relax) goes through one stabilizer. **Smooth**
  turns it on or off: off, strokes follow the controller exactly, shake and
  all (the headset's tracking already smooths a little). **Amount** takes the
  jitter out (measured in time, so it feels the same at any frame rate;
  more also lags a little behind fast moves) and **Lag** is a lazy string:
  the stroke only follows once the tip is that far from it, for straight
  lines and clean corners. It's under More in Draw and Paint, and on the
  Settings sheet for every mode. Seams aren't smoothed (they snap to edges).

  ![Draw with Pencil and smoothing, the Refs page and its tiles, Settings, take smoothing](docs/gp_refs_panels.png)
- **Paint mode**: texture painting with Blender's own texture paint
  brushes (Hard, Soft, Airbrush, Blur, Smear, Erase), pressure-sensitive.
  **Contact** paints where the tip touches the surface, like a brush;
  **Spray** paints where the controller points, at any distance. The left
  hand paints the second color; with no mesh to paint, its trigger on one
  selects it (Sculpt does the same). 8 swatches, hue / saturation / value
  sliders, Swap, and **Pick color**, an eyedropper on anything you see: any
  visible mesh (its texture, color attribute or material color), a reference
  picture, or the one pinned beside the panel (point at it). Reach applies:
  Contact picks at the tip, Spray along the ray. A ring filled with the color
  under each hand shows what a press would take. B takes
  back the whole last stroke. **Set up for painting** gives a mesh UVs
  (Smart UV Project, if it has none) and a 1K / 2K / 4K image.
  **Paint on Height** paints surface detail instead of color: a grayscale
  float image (Blender's Bump paint slot, made the first time, mid-gray) that
  a Bump node turns into normals, so it shades like sculpted detail with no
  geometry. White raises, the left hand's black digs, the gray levels flatten
  to a height (mid-gray is flat again); **Depth** is how far white raises.
  Bump only shows with the material, so Height switches a Solid VR view to
  Material Preview. The channel is just the material's active paint slot, and
  each channel keeps its own colors. A Cycles bake (Normal) turns it into a
  normal map.
- **Rig mode**: build an armature, bind a mesh to it and paint its weights.
  Choosing Rig takes the active mesh as the one to bind (Mesh on the panel
  changes it) and its rig, or the active armature, as the one to build; with
  neither, the first bone starts a new rig whose origin is that bone's head.
  - **Bones** (the rig in Edit Mode): each trigger press places the next
    joint. A click in empty space sets a chain's root; every press after
    that ends a bone at the tip, connected to the last one (hold and move to
    place the joint precisely). A rubber band runs from the last joint to
    your hand in between. Press a joint to carry on from it: the next bone
    is that bone's child, so an inner joint branches (a root's head starts a
    new root beside it). Drag a joint to move it, with the bones connected
    there; press a bone's body to make it the active bone, and drag it to
    move the whole bone (the bones connected at its ends follow). **End chain** (or B, or the left trigger in empty space) ends the
    chain; the left trigger on a bone deletes it (its children are kept),
    as does **Delete bone** for the active one; the header's undo removes
    the last bone made. **Mirror X** (More) builds
    and edits bones off the rig's X = 0 plane in .L / .R pairs.
  - **Bind** gives the mesh an Armature modifier and automatic weights
    (Blender's bone heat; about 0.3 s for a 14k-vertex mesh). Bones that got
    no weights (outside the mesh) are named in the header.
  - **Weights** (the rig in Object Mode): paint the active bone's vertex
    group with a sphere at the tip: **Add**, **Subtract** or **Smooth**,
    pressure-sensitive, with radius and strength; the left hand does the
    opposite (Smooth smooths with both). The weights show on the mesh as a
    heat map, blue (0) to red (1), on the posed mesh. Pick the bone on the
    panel, or touch it: a press near a bone, and nearer to it than to the
    surface, picks it. B takes back the whole last stroke. More: **Mirror
    X** (the mirrored side on the .L / .R counterpart's group), **Show**,
    **Normalize** (deform weights add up to 1) and **Rebind**.

![Weights: the spine bone's automatic weights plus a painted stroke, as the heat map](docs/rig_weights.png)
- **Tools mode**:
  - **Tape measure**: drag to measure. Ends snap to nearby mesh vertices (or
    the grid), labels use the scene's units, and measurements stay until you
    remove them (B removes the last one).
  - **Scene camera**: hold the trigger and the camera follows your controller
    (it looks where you point), with a live **camera preview** above your
    hand. Switch or add cameras and set the lens from the panel. The preview
    can also be pinned next to the hand panel in every mode. Adding, aiming
    or switching cameras never moves you: Blender places the VR viewer by
    its landmark (the stock add-on's default is the scene camera, or the
    world origin while there is none) and re-reads it every frame, so while
    a session runs the base pose is pinned where it starts (a landmark you
    pick on the desktop still takes you there once) and put back when the
    session ends. You move by flying, walking and the grips.
  - **Light**: press in empty space and a light of the **New** type (Point,
    Sun, Spot, Area; B steps through them) appears at the tip, aimed where
    the controller points; keep holding to place and aim it. Press on a
    light to grab it: past the grab threshold it moves with your hand and
    aims where you point, like the camera. The left trigger selects a light
    (hold to move it, keeping its aim) or, in empty space, nothing. The panel
    edits the selected light, or with none selected what new lights get (and
    new lights carry on from the last one you set): 8 colors from candle to
    cool white plus a few gels, Power (logarithmic, 0.1 W to 5 kW; a sun's
    Strength), Radius / Size / Angle / Cone by type, and under More color
    Temperature, Shadow and a spot's Blend. Edit picks any light by name;
    Duplicate, Delete. The headset doesn't draw light objects, so the Light
    tool draws gizmos: a disc with the type's icon in the light's color, the
    aim line, a spot's cone and an area light's panel (blue when selected,
    yellow in reach). Placing a light turns on Scene Lights for Material
    Preview in VR, so it shows.
  - **Look** (the VR view's own shading, not the desktop's): every Tools page
    has Solid / Material / Render, and the **Look** sheet beside them goes
    deeper. Solid: Studio, Matcap or Flat lighting, the studio light or
    matcap from tiles with their previews, Color by material, object or
    random, and Cavity / Shadow / Outline. Material Preview and Rendered: the
    World is Blender's bundled **HDRI** (tiles previewed as mirror balls),
    its Turn, Strength, Background and Blur (switching to HDRI shows it as
    the background, which Blender starts at 0%), or the **Scene**'s world; Lights
    shows the scene lights. **Use as world** builds a real World from the
    HDRI (an Environment Texture, packed into the file, turned and as bright
    as in Material Preview), so Rendered and final renders get the same
    light; with the view on Scene, the sliders then edit that world.

  - **Refs** (reference pictures): pictures to look at while you work,
    placed around you. Choose one from the tiles (the **Refs folder** set in
    the add-on's sidebar, or the .blend file's folder, plus pictures already
    used in the file), then press in empty space: it appears at the tip,
    upright and facing you, and follows the tip while held. Press on a
    picture (either hand) to grab it; it follows your hand and turns with it.
    The selected one has Size, Opacity, **Face me** (also B), Delete and
    **Pin**, which shows it beside the hand panel in every mode. They're
    Blender's own image empties (Add > Image > Reference does the same on
    the desktop, and those show too); the headset doesn't draw empties, so
    VR Sculpt draws them (Show in VR turns that off). Paint's **Pick color**
    takes colors from them, the pinned one included.

  ![The Light page, the Look sheet, matcap and HDRI tiles](docs/lookdev_panels.png)
  ![Lights and their gizmos around a gold ball in Material Preview](docs/lookdev_scene.png)
  ![Reference pictures around the scene, one pinned beside the panel, and Pencil strokes](docs/gp_refs_scene.png)
- **3D grid and snapping**: a lattice of points around the controller tips,
  in scene units. Snap to Grid snaps new primitives, grabbed objects and tape
  ends. In Model mode, **Surface** makes a grabbed object sit on the mesh
  surface near it (within 3 cm), its Z turned to the surface normal: an
  object stands on it, a cutter sinks halfway in (so a cylinder drills a
  hole). Twisting still turns it about the normal; pull away and it's free.
  **15°** turns grabbed objects in 15 degree steps.
- **Symmetry**: Model mode mirrors the selected object on X / Y / Z with a
  live Mirror modifier around a "VR Mirror Center" empty (Here puts it at
  your left hand). Sculpt mode has X / Y / Z symmetry for both engines (the
  native engine uses the mesh's own symmetry flags).
- **Walk and Fly navigation** on the thumbsticks, switchable while in VR.
  Walk keeps you level, follows floors, slopes and stairs under you (but not
  tables or walls), and snap-turns. Fly goes where you look, with up/down and
  smooth turning. The speed is in hand space, so it scales with the world.
- **Grip grab that can turn the world.** Hold a grip and the world follows
  that hand. **Grip: Move** (the default) only moves it, and both grips zoom,
  like Blender's own grab. **Turn** also turns it with your wrist about the
  vertical axis, so the horizon stays level, and both grips turn it with the
  line between your hands; **Free** lets one hand tilt it too.
- **Tracking objects**: "VR Headset", "VR Hand Left" and "VR Hand Right"
  empties in a "VR Tracking" collection follow the headset and controllers,
  with the trigger, grip and stick values as custom properties, for parenting
  and drivers. Record keyframes them on every frame while the timeline plays.
- **Floating desktop window you can use from VR** (Windows): the whole
  Blender window on a screen in VR, menus and popups included, so editors
  without VR tools (compositor, geometry nodes, shader editor, any add-on's
  UI) work without taking the headset off. The right controller drives the
  real mouse while it points at the screen: trigger = left button (drags
  work), left trigger = middle button (pan / orbit), B = right click, right
  stick = scroll wheel. A virtual keyboard (sticky Shift / Ctrl / Alt) opens
  from the screen's title bar; drag the title bar to move the screen. It
  travels with you when you move. On other systems the screen is view only.
- **Animation**: a timeline strip next to the hand panel, in every mode:
  a frame scrubber with the selection's keys marked, play / stop, frame
  and key stepping, Key / Delete key, **Auto** (Blender's Auto Keying, which
  also keys objects and the camera when you let go of a VR grab), the
  interpolation of the keys on this frame, and Start / End to set the range
  here. Settings (the gear on the hand panel): **Timeline** shows or hides
  the strip from VR.
  - **Motion paths in 3D**: the selection's paths with a tick per frame
    (so spacing shows) and a marker on every location key. Grab a marker
    and drag to move that key; the path follows.
  - **Onion skin for meshes** (Blender only has it for Grease Pencil):
    see-through copies of the selection at the previous / next keyframes or
    every N frames, red before and green after, fainter further away. For a
    selected armature, the meshes it deforms are ghosted. Computed in a
    timer and cached (a few ms for a small rig), hidden while playing.
- **Pose mode**: pose any armature with the controllers, no constraints
  added to the rig. Choosing Pose puts the active mesh's rig (or the active
  armature) in Pose Mode; the bones are drawn on top of everything, and the
  one in reach of a tip lights up. To pose another character, touch it (its
  mesh or a bone) with the left trigger at least 10 cm from the posed rig's
  bones, or with no rig posed: its rig goes into Pose Mode instead.
  - **FK**: grab a bone and it turns about its head so the grabbed point
    follows your hand; twist the controller to roll it. Turning the
    controller in place turns the bone too (up to 25 cm from the joint in
    full, less further out, where a wrist's tremor would swing the far end;
    swinging your arm, which turns the wrist along, isn't counted twice, and
    turns under 0.1 degrees are ignored so a held bone doesn't wander). A
    free bone (the root, or one not connected to its parent) grabbed near
    its head moves with your hand instead.
  - **IK**: grab a bone (a hand, a foot) and it follows your hand, position
    and rotation, while 1-6 parent bones bend to reach.
  - **Mirror X** poses the .L/.R counterpart the same way. Reset bone /
    Reset pose.
  - **Curl** (on by default): pulling or pushing a grabbed bone along itself
    also scales it along its length, gently (0.6 of the motion, in bone
    lengths, past a 10% dead zone so a swing's wobble doesn't count; a bone
    longer than 10 cm in your hands counts 10 cm as its length, so a long
    ear master curls with a normal push). Only bones whose length a driver
    reads are scaled: Rigify's finger, toe, ear and tail masters, which close
    their chain when pushed in and open when pulled out. A curling grab holds
    the bone by its far end, so pushing in doesn't pass its head, and always
    turns it, even near its head (where a free bone would otherwise move).
  - **Limits**: bone rotation modes, rotation and location locks, and Limit
    Rotation / Limit Location constraints (Local Space) hold in FK, IK and
    moves. IK also holds the bones' IK limits and IK locks (Bone > Inverse
    Kinematics), the way Blender's IK does. Each limit is applied at every
    step of the solve, so when a joint can't bend further, the rest of the
    chain makes up for it. Try it on `tests/add_ik_limits_rig.py`, which
    adds an arm with a one-way elbow hinge, a no-twist upper arm, a limited
    wrist and a slider bone.
  - With Auto on, letting go keys the bones you moved. Key / Delete key, the
    timeline's key ticks, key jumps and interpolation work on the selected
    bones, and the selected keyed bones get motion paths.
  - **Production rigs (Rigify)**: only the bones you'd see in Blender are
    drawn and grabbed (bone collections and hidden bones respected, so no
    ORG / MCH / DEF bones and no unused poles), as their custom shapes:
    grab the ring around the wrist, the box around the hips. Rigify
    metarigs are left out of the rig picker.
    - Grabbing a control of a limb's inactive side switches the limb, in
      place: an FK control of an arm in IK snaps the FK chain to the arm
      and sets IK_FK to FK; the IK hand or foot (or the heel, toe or pole)
      of a limb in FK snaps the IK controls to it and sets it to IK. With
      Auto on, the switch is keyed with the bones. Going to FK is exact.
      Going to IK keeps hands and feet in place, but Rigify's IK chains
      stretch a little (IK Stretch), so the elbow or knee can move by a
      centimeter or two; a rear paw (3-bone leg) lands its heel as close
      as its IK can make it.
    - The inactive side's controls are drawn where a switch would put them:
      an IK arm's FK rings sit on the arm (Rigify leaves them where they
      were last posed, which looks like a detached rig), and an FK arm's IK
      hand sits on the hand. Grabbing one switches the limb, so nothing
      jumps. A limb part way between IK and FK is drawn as it is.
    - Bones that steer the rig's own IK (hand_ik, foot_ik, poles) are
      moved with your hand in FK and IK alike: the rig solves the limb.
    - A limb's settings gear (thigh_parent / upper_arm_parent: Rigify locks
      it, nothing follows it) turns the limb from its root instead: thigh_fk
      in FK, thigh_ik in IK (which only twists, swinging the knee). It turns
      with the controller, wherever your hand goes.
    - A tail's segments land under your hand even though each adds its
      parent control's curl (their Copy Rotation is taken out of what's
      written). The tail master, drawn as the ring at the tail's tip, curls
      the tail so that ring follows your hand as far as the curl can take it.
    - Tweak controls (the small spheres, which can only twist) are moved
      wherever you grab them, so they bend and stretch the chain: pull a
      tongue's tip tweak out of the mouth to stretch it.
    - IK bends visible bones only, passing hidden helper bones that just
      follow their parent (Rigify's MCH-hand_fk), so IK on an FK hand bends
      the FK forearm and upper arm. It stops at a helper that is driven.
    - Bind does the same: a bound IK hand moves the arm by the rig's IK, a
      bound FK hand switches its arm to FK first.
  - Without a rig (Rig: Objects), the trigger moves the objects it touches,
    so props can be animated the same way.
- **Puppeteering**: **Bind L / Bind R / Bind head** ties the active bone (or
  object) to that controller or the headset: it keeps its offset and follows
  you live, with IK if the IK tool is on (bind a hand and the arm comes
  along). **Rec** counts down 3 seconds (with haptic beeps), then plays the
  timeline from the start and keys every bound bone, its IK chain and
  whatever the triggers are posing, on each frame, until Stop or the end of
  the range. A take only replaces what it records, so takes layer: the head
  first, then each hand. **Smooth** (on by default) smooths the take's keys
  when it ends, over the frames you set (1.5 by default); off, takes keep
  every wobble.
- **Physics mode**: set up Blender's own simulations and spring bones, run
  them, and play with them using your hands.
  - **Objects**: touch a mesh to select it (hold to move it), then make it
    **Off**, **Rigid** (an active rigid body: mass, bounce; More: shape,
    friction, air drag), **Static** (a passive rigid body that things land
    on), **Cloth** (Blender's Cotton / Denim / Leather / Rubber / Silk
    presets, stiffness, pressure for balloons, mass, self collision, and
    **Pin**: none, a vertex group, or **Top edge**, which pins the highest
    row of the mesh as it stands, for curtains and flags) or **Soft** (a
    closed cloth held out by internal springs, which squashes and wobbles:
    stiffness, pressure, mass, self collision). Rigid and Static bodies get a
    Collision modifier too, so cloth and soft things land on them. It's all
    Blender's data (the Physics tab on the desktop shows the same).
  - **Simulate** (or B) plays the timeline from the start, every frame (the
    simulation only steps frame by frame); **Reset** goes back to the start.
    The **Simulation** sheet (More) has gravity, speed, the length (the
    scene's frame range, which the caches follow), and **Keep run**, which
    bakes what was just played (hands and all) so it plays back the same;
    **Clear kept** lets it run again.
  - **Spring bones**: touch a bone of the selected rig (or of the selected
    mesh's rig) and give it a **Spring**; **Whole chain** gives the bones
    below it the same one. A spring bone lags, overshoots and settles when its
    parent moves, with stiffness, damping and gravity. It's simulated live in
    VR (and while the timeline plays) on top of the bone's own pose, so keys,
    Pose mode and the desktop still pose it. **Bake** keys the frame range
    and turns those springs off; **Rest** puts them back on their pose.
  - **Hands** (a toggle, or right stick click): the controller tips push
    rigid bodies, cloth, soft things and spring bones. The trigger then
    **grabs**: a rigid body follows your hand while held and flies on with
    its speed when you let go (it starts the next run where it was); a spring
    bone's tail follows your hand and swings when let go; or, with **Push /
    Pull**, it's a force at your hand: the right trigger pulls things in, the
    left pushes them away, harder the more you squeeze.

  ![Rigid, Rigid with More open, Cloth](docs/physics_panels.png)
- **Passthrough** toggle (Blender's own; needs a runtime that supports it).
- **Hand panel** above the left controller: an icon rail for the nine modes,
  each mode's 3-5 most used controls up front and a **More** row for the rest;
  the selected object's settings, Settings (grid, navigation, view, reveal,
  tracking) and pickers open as a second level with a Back button. It shows
  when you turn your left wrist toward your face, like checking a watch, and
  fades when you turn it back; **Pin** (the pin icon, or a left stick click)
  keeps it shown. With Reveal set to Always, the left stick click hides it
  instead (pointing at its ghost still shows it for a moment), and brings it
  back. Point at it with the right controller and pull the trigger.
  While the left trigger holds something (a grab, an inverted stroke), the
  panel drops to 20% opacity so you can see what that hand is doing.
  The full map of where everything is: [docs/ui_panel.md](docs/ui_panel.md).

![The hand panel in every mode, with More closed and open](docs/ui_panel_modes.png)

## Controls

| Input | Sculpt mode | Model mode | Draw mode | Paint mode | Rig mode | Pose mode | Physics mode | Tools mode |
|---|---|---|---|---|---|---|---|---|
| Right trigger | Sculpt | Drag in empty space: create. Inside an object: grab. New as Cut / Union / Intersect: drag on the selected object to add a cutter | Draw / Curve: add a point (drag: handles) / Edit / Erase | Paint / pick color | Bones: place the next joint; on a joint, carry on from it (click) or move it (drag); on a bone, select it (click) or move it (drag). Weights: paint, or pick the touched bone | Grab a bone (FK / IK), or an object without a rig | Select an object (hold to move it) or a bone of the selected rig. Hands on: grab and throw a body or a spring bone, or Push / Pull: pull | Measure / aim the camera / Light: place a light, or grab one to move and aim it / Refs: place the chosen picture, or grab one |
| Left trigger | Sculpt, inverted for Draw / Inflate (configurable). No mesh to sculpt: touch one to select it | Same as right | Same as right; Edit: delete the curve point it presses | Paint the second color. No mesh to paint: touch one to select it | Bones: delete the touched bone; in empty space, end the chain. Weights: the opposite brush | Same as right | Same as right; Push / Pull: push | Same as right; Light: select a light (hold to move it), in empty space nothing; Refs: grab a picture |
| Right trigger, pointing at the hand panel | Press buttons, drag sliders, step steppers (hold to repeat) | Same | Same | Same | Same | Same | Same | Same |
| Y (left) | Next mode (Sculpt, Retopo, Model, Draw, Paint, Rig, Pose, Physics, Tools) | Same | Same | Same | Same | Same | Same | Same |
| B (right) | Next brush | Next primitive in the Add list | Undo the last stroke; with a curve open, finish it | Undo the last paint stroke | Bones: end the chain. Weights: undo the last weight stroke | Switch FK / IK | Simulate / stop | Remove the last measurement / next camera / next light type / turn the picture to face you |
| Left stick | Walk / fly (move) | Same | Same | Same | Same | Same | Same | Same |
| Right stick | Walk: snap turn. Fly: up/down, turn | Same | Same | Same | Same | Same | Same | Same |
| Left stick click | Pin / unpin the hand panel (Reveal Always: hide / show it) | Same | Same | Same | Same | Same | Same | Same |
| Right stick click | Open / close Frame Object | Same | Same | Same | Same | Same | Same | Same |
| Right trigger on a motion path key | Drag the key | Same | Same | Same | Same | Same | Same | Same |
| Either trigger on a gizmo handle | | Move along / turn around / size along that axis; the outer ring sizes evenly | | | | | | Light, Refs: same as Model |
| Grip | Hold the world: move, turn (Grip setting); both grips also zoom | Same | Same | Same | Same | Same | Same | Same |
| A / X | Blender's stock VR navigation reset (unchanged) | Same | Same | Same | Same | Same | Same | Same |

Pointing at the desktop screen (in any mode, unless the tip is touching
something you're working on): right trigger = left mouse button, left
trigger = middle button, B = right click, right stick = scroll wheel.
Pointing at its title bar: drag to move it, or press Keyboard / Hide.

Left-handed (**gear** > Handed > Left), swap Left and Right in this table:
Y and B trade jobs, so do stick movement and the triggers. **Frame Object**
stays on the physical right stick. It switches live, no session restart needed.

**Frame Object** lists visible geometry in the active view layer, including
geometry far from the origin. While in VR, click the right stick, point at an
object in the hand panel, and press the main trigger. The headset view moves
to fit the object in front of you, preserving the original Studio RM coordinates.

The picker also has **Native Floor** and **Edit Mode** switches. Native Floor
controls Blender's XR **Display Grid Floor**. The grid stays on the world XY
plane at Z=0, and framing raises the XR far clip distance when that plane
is farther away than the geometry. The desktop XR mirror has separate floor
and clipping options, which the add-on synchronizes while using Native Floor.
The native floor can be occluded by terrain. Look down toward an open area.
In **VR Extras → Grid**, **Copy Floor Diagnostics** captures the last frame,
XR and mirror settings, viewing direction and possible geometry occlusion.

After choosing a mesh, reopen **Frame Object** and toggle **Edit Mode** to
enter or exit Blender's native mesh Edit Mode with vertex selection active.
VR navigation remains available. Use Blender's native editing controls to
change the mesh.

For Windows updates, end the VR session and disable both **VR Sculpt** and
**VR Sculpt Datamine** before selecting **Install from Disk**. Keep Blender
open, then enable only **VR Sculpt Datamine** after installing.

To show headset and controller tracking in the Outliner, press **N** in the
3D Viewport and enable **VR → VR Extras → Tracking → Objects**. While in VR,
expand **VR Tracking** for **VR Headset**, **VR Hand Left**, and **VR Hand Right**.

Trigger teleport and the stock stick navigation are replaced while "Sculpt
With Triggers" is on. The setting applies when the VR session starts.

## How it works

- **Controller input.** OpenXR action sets can't be added once a session has
  started, and Blender syncs a single action set. So a
  `xr_session_start_pre` handler, inserted before the stock add-on's, edits
  the stock `blender_default` action map: it copies the teleport trigger
  bindings for every controller profile into a `vrsculpt_stroke` action
  (modal operator), and copies B/Y and stick-click bindings for brush and
  radius cycling ([actions.py](vr_sculpt/actions.py)).
- **Strokes.** [operators.py](vr_sculpt/operators.py) runs a modal operator
  per hand. XR modal events arrive every frame while the trigger is held; a
  90 Hz timer that polls the controller pose is a fallback. Errors end the
  stroke cleanly instead of leaving a timer running.
- **Python engine** ([brushes.py](vr_sculpt/brushes.py)): vertex positions in
  numpy, a hash grid for brush queries, CSR adjacency for smoothing, one
  `foreach_set` + `mesh.update()` per frame.
- **Native engine** ([native.py](vr_sculpt/native.py)): calls
  `bpy.ops.sculpt.brush_stroke` once per dab with a stroke element at the
  controller tip. **Dyntopo** is Blender's own: Sculpt > *More* > Dyntopo runs
  `sculpt.dynamic_topology_toggle`, and the detail (Brush: edge length as a
  percentage of the brush; Constant / Manual: edge length, with Fill =
  `sculpt.detail_flood_fill`) and refine (Split / Collapse / Both) rows edit
  the sculpt tool settings directly. Blender's Relative detail is in pixels of
  the desktop view, so turning dyntopo on from VR switches it to Brush. It
  refuses a mesh with Multires. The Python engine has no dyntopo: a bmesh
  round trip alone takes ~20 ms on a 50k-vertex mesh, before any splitting.
  The brush list is `native.CATALOG`; `native.unusable()` refuses a brush whose
  requirement is missing before any dab. **Drag brushes** (`native.is_drag`:
  Grab, Snake Hook, Elastic, Thumb, Nudge, Pose and the dragging cloth ones)
  take hold of the vertex nearest the tip at the press, then each step of the
  tip is a dab of its own from where that vertex is now (read back from the
  mesh; with dyntopo, Multires or a shape key, moved by the step times the
  strength), with the desktop view orthographic and looking across the step
  (`NativeStroke._drag_dab`). They skip Smooth (it's a grab).
- **Shading through dyntopo** ([shading.py](vr_sculpt/shading.py)). Dyntopo's
  sculpt mesh has no modifiers, so VR Shading doesn't show on it: it draws the
  mesh's own face shading, and new faces take it from the faces they split.
  So just before a session starts, from VR, the mesh's faces take the VR
  shading's look. Auto can only be all smooth there, and hard edges don't show
  (a box's corners go soft); the modifier decides again when the session ends.
- **The hand's lines** ([lookdev.py](vr_sculpt/lookdev.py)). A material on the
  view layer's override, so the mesh and its materials aren't touched: stripes
  from the angle of the reflection vector against the board's axis (the hand's
  up), so they read the shading normals and nothing else. The hand's values are
  node inputs, set from the live timer; changing them doesn't recompile. An
  object property read by an Attribute node marks the mesh that shows them,
  and everything else is gray. The override leaves before any save.
- **UVs through dyntopo** ([rest.py](vr_sculpt/rest.py)). Dyntopo resets
  every face-corner layer and scrambles shape keys (below), but carries point
  attributes onto its new vertices. So before a session each vertex gets its
  position as a hidden attribute (`.vrs_rest`), the mesh is copied with its
  vertices there (a fake-user source mesh), and shape keys become offsets
  from the basis. When the session ends, each corner is matched to the source
  in rest space and takes its value from the source triangle there
  (interpolated; the nearest corner for int data), and the shape keys are
  rebuilt with their settings, action and drivers. A mesh with several
  materials and nothing else gets a session too, for the undo case below.
  A corner prefers its face's
  own source polygon, and where the nearest triangle's UV jumps by more than
  the face's UV size it is across a seam and extrapolates the face's own, so
  nothing smears across seams. Sessions close from the live timer however
  Sculpt Mode is left (after Edit Mode, if that's where it went), and the
  corners also come back right away when dyntopo is turned off. Untouched
  vertices and triangles are matched exactly with numpy; only new ones need
  the BVH. About 0.4 s for 32k vertices / 65k faces when leaving Sculpt Mode.
  While a session runs, Blender draws the patches a stroke rebuilt with UV
  (0, 0) (they're without UVs inside its sculpt mesh, out of Python's reach).
  The texture icon beside Edge (*Show texture*) leaves Sculpt Mode, restores
  and comes back in, where dyntopo draws the restored mesh textured: 0.12 s at
  10k vertices, 0.43 s at 33k. **Auto** does it 2 s after the last native
  dyntopo stroke, from the live timer, when no trigger is held. Each one adds
  three undo steps (leaving, the restored mesh, entering), so an undo stops
  on the whole mesh before it reaches the session before, which Blender
  brings back without its attributes (see "What we learned about dynamic
  topology"). If an undo gets there anyway, the session's end matches the
  mesh to the source by where its vertices are now (no rest positions left)
  and also gives back the face and point layers it lost (material indices,
  attributes, the shape key offsets).
- **Retopo mode** ([retopo.py](vr_sculpt/retopo.py)): the reference's
  evaluated mesh goes into a BVH tree in world space (about 50 ms for 100k
  triangles), built when the mode starts and again only when the reference
  moves or its geometry changes (a depsgraph handler counts its updates).
  Where the tip lands is the closest surface point within 5 cm, or, with the
  tip inside the mesh, the first hit from the controller toward it. The
  result is parented to the reference with an identity parent inverse, and
  its `vrs_retopo_of` ID property points at it. Strip and Quad edit a bmesh
  made from the mesh at the press (a KD tree of its vertices for snapping),
  written back with `to_mesh()` when a face is made or a vertex moves, in
  Object Mode. Each new face is turned to face out of the reference (the
  surface normal at its center), so neighbors agree. Quad's four clicks
  become the shortest of the three ways round that keeps the edges already
  between them; the open quad is kept as vertex indices and positions, and
  checked at the next press. Relax and Tweak only move vertices: positions in
  numpy, one `foreach_set` per frame. Mirror X is a matrix from world space
  to the mirror image across the reference's local X; new vertices get a
  twin at the exact mirrored position, the brushes move the tip's side and
  set the twins from it, and the off hand sweeps the mirrored path too. The
  headset drawing is our own: positions, edges, border edges (one face),
  triangles and face centers are read into numpy when the mesh changes (our
  writes bump a counter; changes made elsewhere are caught by comparing
  positions every 0.25 s) and drawn with a small shader that pulls each
  vertex toward the eye by 0.3% of its distance: flat quads sag under a
  curved surface, and at 0.1% the reference showed through them. Edges hidden
  behind the reference are drawn faintly, without depth test. On the desktop
  the mesh shows as a wire in front while it's edited (its own display type is
  kept in an ID property and put back after). On a 100k-face reference: a
  strip update 0.5 ms at most, a Relax step 0.1 ms, the drawn arrays and the
  hover tests 0.2 ms.
- **Model mode** ([interactions.py](vr_sculpt/interactions.py),
  [primitives.py](vr_sculpt/primitives.py)): the same trigger operator picks
  a handler per press: hand panel, grab, or create. Primitive settings are a
  property group on the object whose update callbacks rebuild the mesh with
  bmesh. Booleans, finish, arrays and solidify are modifiers managed by
  [hardsurface.py](vr_sculpt/hardsurface.py); a cutter is found from the
  Boolean modifiers that point at it, so the .blend stays plain Blender data.
  [shading.py](vr_sculpt/shading.py) builds the "VR Shading" node group
  once per file. Faces are set smooth (or flat), and edges sharp where
  (angle > Angle or `sharp_edge`) and not `vrs_soft`. Blender's Smooth by
  Angle wouldn't do: it keeps flat faces flat, and its Ignore Sharpness also
  drops hand-marked edges.
  [uv.py](vr_sculpt/uv.py) runs Blender's `uv.unwrap` / `smart_project` /
  `pack_islands`, which only work in Edit Mode: the object goes into Edit
  Mode alone and comes back, with its selection, the other selected objects
  and pins put back. Fix copies the brushed faces (with their seams and the
  border pins) into a temporary mesh, unwraps that and copies the UVs back.
  The checker / stretch / island view is built from the evaluated mesh in the
  app timer when the geometry changes (a depsgraph handler counts changes) and
  drawn with a small shader on the surface, like the rig's heat map. Islands
  are connected components over the edges whose UVs match on both sides and
  that aren't seams. During a seam stroke only the seams change, so it keeps
  the slow part (which faces meet where: ~190 ms at 135k faces) and redoes the
  rest (~5 ms), and rebuilds the colors only when an island really splits.
  Tidy keeps every face's island and rewrites seams from them, so boundaries
  stay on edges and any number of islands can meet. Smoothing is threshold
  dynamics: each island's mask is blurred across the brushed faces, faces
  outside holding still, and each face goes to the strongest. During a stroke
  it writes the seam attribute without `mesh.update()`, which it does once on
  release: the headset's seams read the attribute.
  Slice finds where the plane crosses the mesh, one connected curve per toe,
  and keeps those passing within the blade's reach. The faces they cross (and
  the ring around them) are split between the plane's two sides by a minimum
  cut, each edge costing its length plus a little for its distance from the
  plane. Short straight loops beat staircases that hug the plane, and the
  result is the outline of a set of faces, so it can't have a loose end. The
  max flow is plain Python, but only on that band of faces: 12 to 40 ms per
  update at 135k faces, and the preview skips frames to stay under a share of
  them.
  Twist and Size don't touch the mesh during the stroke: the shader transforms
  the island's UVs from two uniforms, so they cost nothing per frame on a dense
  mesh. The write and the pack happen on release (~1.4 s at 135k faces; Repack
  off skips the pack).
  Surface snapping ([snapping.py](vr_sculpt/snapping.py)) builds BVH trees
  of the meshes near a grabbed object on first use and keeps them for the
  grab.
- **Draw mode** ([strokes.py](vr_sculpt/strokes.py), [drawing.py](vr_sculpt/drawing.py)):
  a stroke is a Curves object with one Catmull-Rom curve through its
  samples, in object space: position, half the width as `radius`, and the
  frame normal (the controller's side vector, carried along without flips)
  as `custom_normal` with normal mode Free, written with `foreach_set`
  (`resize_curves` as it grows, about 0.2 ms a frame with the modifier's
  evaluation). An ID property keeps the style, mirror axes and center and
  taper. The "VR Stroke" node group (built from Python once per file,
  tagged with a version) sweeps a circle or a line along the curve, scaled
  by the radius times the taper ramps (from the spline parameter, as
  `taper_envelope`), switches on a Style menu and joins reflected copies
  per mirror axis with their faces flipped back. In 5.4 modifier inputs are
  set through `mod.properties.inputs.<identifier>.value` (no ID properties
  on the modifier), only while a stroke is drawn, so a Style changed in the
  modifier survives Edit. A Curves object can't go through
  `meshes.new_from_object`, so turning one into a mesh copies the evaluated
  geometry's mesh. The headset draws a bare curve one pixel wide, so the
  overlay draws Raw strokes as a 3-pixel line. Strokes from before 0.14 are
  meshes with all their samples in the ID property, still rebuilt with
  numpy. Notes are 3D annotation strokes, one layer per
  color. Pencil strokes ([pencil.py](vr_sculpt/pencil.py)) are Grease
  Pencil v3 strokes grown a point at a time (`add_points`, about 0.01 ms
  each) in the object's space; each stroke is fetched again before it's
  written, since growing one moves the points of the strokes after it.
  Bezier curves ([curves.py](vr_sculpt/curves.py)) are edited in Object
  Mode through `bezier_points`: Blender recomputes auto and vector handles
  as a point's position is set, but doesn't keep an aligned pair in line or
  move a point's handles with it, so the handlers do. RNA can't remove a
  Bezier point, so inserting (a de Casteljau split, which keeps the shape)
  and deleting rebuild the spline. The open curve is kept by name and let
  go on undo; each placed point is a quick-undo entry.
- **Smoothing** ([smoothing.py](vr_sculpt/smoothing.py)): the trigger
  operator passes the tip through a `Stabilizer` before a handler with
  `smooth = True` (or the sculpt stroke) sees it: a lazy string of the Lag
  length, then exponential smoothing with a time constant of up to a
  quarter second (Amount^4, so 50% is about 16 ms). Grabs, presses and
  placing things aren't smoothed. Takes: when one ends, the keys it wrote
  on its targets' transform curves get a Gaussian over its frames, ends
  held; quaternion curves are made sign-continuous, smoothed as one and
  normalized.
- **Reference pictures** ([refs.py](vr_sculpt/refs.py)): an image empty's
  picture is `empty_display_size` on its longer side, offset by
  `empty_image_offset`; VR draws it as a quad with the image's GPU texture
  (`gpu.texture.from_image`, cached per image and dropped on undo) at the
  empty's alpha, depth tested. Thumbnails go through look dev's preview
  cache (OpenImageIO, no image data made), fitted into the square tile.
- **Gizmo** ([gizmo.py](vr_sculpt/gizmo.py)): the trigger operator asks it
  first, after the hand panel: a tip within 1.2 cm of a handle takes it,
  either hand. Handles are measured in a frame taken at the press (origin,
  axes, the outer ring's normal toward the headset), so the axis doesn't
  move under the hand. Move projects the tip's travel on the axis, Turn adds
  up the signed angle between successive spokes around it (so it goes past
  half a turn, and holds while the tip is near the axis), Size divides the
  tip's distance along the object's own axis (or from the origin) by where
  it took the handle. The result is set on `matrix_world`: a turn and a move
  around the origin, a size as `start @ Diagonal`, so a turned object keeps
  its turn. It waits for `DragGate` like a grab, and keys with Auto Keying
  when let go. Drawn with one smooth-color batch of lines and one of
  triangles, without depth test.
- **Stroke orientation**: each sample's frame normal is carried along the
  path (a rotation-minimizing frame), never taken straight from the
  controller. Projecting the controller's side axis across the stroke breaks
  down when you draw along that axis (the usual sideways stroke) and flips
  180 degrees, which made bow-ties and knots. Tubes are twist-free; ribbons
  turn toward the controller only when its side axis clearly stands across
  the stroke (judged over the last 2 cm, so jitter doesn't count), at most
  half a turn per 10 cm, and never flip.
- **Hand panel** ([vr_ui.py](vr_sculpt/vr_ui.py), [menus.py](vr_sculpt/menus.py),
  [presence.py](vr_sculpt/presence.py), [gfx.py](vr_sculpt/gfx.py)): rows of
  widgets on a card that faces the headset; the right controller's aim ray is
  intersected with the card's plane. Everything is drawn from triangles in one
  batch per panel (rounded rects, vector icons) plus `blf` text; the batch and
  the fitted text are kept in panel space and reused until a widget looks
  different or an animation runs, so a steady panel costs about 0.2 ms per eye.
  Hover, presses, the segmented controls' sliding pill and the panel's fade are
  time-based (they don't speed up with the extra draws per frame). The reveal
  rule compares the left controller's -X axis (the back of a left hand) with
  the direction to the head, and the head's view direction with the hand, with
  hysteresis. A select opens a picker page (categories first, then a paged
  grid). The brush buttons show Blender's own brush previews: `native.py`
  reads them from the essentials brush .blends into `bpy.data.temp_data()`
  (nothing is linked into the open file; about 50 ms per file, the first time
  a page needs them) and makes 128 px textures on first draw. A row too
  narrow for picture and name shows only the pictures, named on hover.
- **Controller models** ([controllers.py](vr_sculpt/controllers.py)): drawn
  with `gpu` from a compact .npz per hand (mesh split into parts, texture,
  how each part moves). The bundled ones are Meta's Quest Pro controllers.
  Get From Runtime starts a background Blender
  ([controller_worker.py](vr_sculpt/controller_worker.py)) that finds the
  active runtime as the OpenXR loader does (`XR_RUNTIME_JSON`, then the
  registry on Windows or the XDG config folders on Linux), loads its
  library over ctypes, negotiates with it as the loader does,
  and makes an OpenXR instance of its own with a headless session and the
  Khronos render model extensions: it asks for the interaction render
  models, keeps the two with a hand's subaction path and moving parts,
  measures each model's space in that hand's aim pose space
  (`xrLocateSpace`), and converts its glTF (a part per node, one shared
  texture, V flipped) into the same .npz format in the extension's user
  folder, where it's drawn instead of the bundled one. Each button part
  keeps its key letter (the legend shows it) and a role: which of our
  buttons moves and lights it. Face buttons follow Touch's layout, the one
  the stock bindings assume (Y / B on top, X / A below, the hand's own
  letters first); extra buttons, like X / Y on a controller that has all
  four, are drawn but never light up. Which physical button SteamVR
  really binds is still to do ([docs/controller_bindings.md](docs/controller_bindings.md)). The glTF has no
  press animation, so the motions are guessed from the shapes: face
  buttons sink 1.5 mm along their mean face normal, the stick tilts 20
  degrees about its base (the face plate's normal is its axis), the
  trigger swings 15 degrees back about the lateral axis from its top edge,
  the grip squeezes 2 mm in. See "What we learned about controller models"
  for why it can't run during a session.
- **Primitive catalog** ([catalog.py](vr_sculpt/catalog.py)): runs the Add >
  Mesh menu's draw functions (including ones extensions appended) against a
  recording layout, collecting each `layout.operator(...)` with its preset
  properties and following `layout.menu(...)` into submenus.
- **Kit parts** ([kit.py](vr_sculpt/kit.py)): reading a .blend reads the
  whole file, and asset libraries hold files of hundreds of megabytes, so
  libraries are listed by a background Blender
  ([kit_worker.py](vr_sculpt/kit_worker.py), `--background
  --factory-startup`), never in the session. It links each file's assets
  and writes their catalog, tags and preview (raw RGBA, at most 128 px) to
  a cache folder in the extension's user directory, one json per file,
  checked against the file's size and time. The session only reads that
  cache: the live timer takes each file in as the worker finishes it, so
  parts appear while it works. Listing starts when you're in Model mode in
  VR, so it's usually done before you open the Kit, and a later session
  lists from the cache with no worker at all (here: 7 ms to start, 1.1 s
  of worker for a 2.9 GB library, 3 ms from the cache, 5 ms for 44
  thumbnails). The catalogs come from the library's
  `blender_assets.cats.txt`. Thumbnails become GPU textures a few per frame
  as the panel draws them (a `tile` widget). Placing appends with `reuse_local_id` and `clear_asset_data`;
  a collection appended once is reused for every instance. Drop is a
  `MoveObject` that always surface-snaps; Stamp projects the tip onto the
  nearest surface (the same BVH trees) and places parts at exact spacing
  along the sweep, joining cutter stamps into one mesh with bmesh. Add to Kit
  writes the part with `bpy.data.libraries.write` and renders its preview
  offscreen with `gpu` (a lit three-quarter view, cutters in red).
- **Operator primitives** ([generic.py](vr_sculpt/generic.py)): the object
  stores its menu entry and the settings changed in VR; a change re-runs the
  operator and swaps the new mesh in. Drag-to-create scales length settings,
  then corrects with a uniform object scale so the shape fills the box
  exactly. Generators slower than 40 ms (e.g. Wall Factory) regenerate on
  slider release instead of every frame.
- **Animation** ([anim.py](vr_sculpt/anim.py), [paths.py](vr_sculpt/paths.py),
  [onion.py](vr_sculpt/onion.py)): 5.x actions are slotted, so F-curves come
  from the action slot's channelbag (`bpy_extras.anim_utils`). Motion paths
  are Blender's own (`object.paths_calculate`, about 30 ms for 60 frames),
  recalculated at most 10 times a second while keys change, and drawn in
  the headset from `motion_path.points`. Dragging a marker shifts that
  frame's location keys (and handles) by the hand's motion in the parent's
  space. Onion ghosts are computed in the app timer: `frame_set` to each
  ghost frame, the evaluated mesh's triangles to world space with numpy,
  then the frame is put back; they're cached until the frame, the keys or
  a watched object change (a depsgraph handler), and drawn as translucent
  batches with depth test.
- **Pose mode** ([pose.py](vr_sculpt/pose.py)): a `Follow` object holds what
  a grab started from (the bone's world matrix, the grabbed point, the
  controller pose) and each frame works out the bone's new armature-space
  matrix: a swing from the grabbed point's old direction to the tip's, plus
  the controller's twist about the bone (FK); the controller's motion applied
  rigidly (free bones, bindings); or, for IK, the rigid target for the
  bone's head with Cyclic Coordinate Descent bending the parent chain (from
  last frame's pose, so it doesn't jump between solutions). The matrices go
  back through `Bone.convert_local_to_pose(invert=True)` with each bone's
  new parent matrix, so a whole chain is written in one pass without
  waiting for Blender to re-evaluate the pose, and only the rotation (plus
  location for free bones) is set, in the bone's own rotation mode and locks.
  Mirror X writes the counterpart's local rotation as `(w, x, -y, -z)` and
  location as `(-x, y, z)`, like Blender's pose flip. In 5.x bone selection
  is `PoseBone.select`, and Pose Mode hiding is `PoseBone.hide` (Rigify
  drives it to hide unused poles). Onion ghosts change frames, which
  re-applies keys, so the pose (and objects' transforms) are saved first
  and put back.
  - Bones are drawn and picked from one `Geometry`: custom shapes placed as
    Blender's draw code does (the shape-transform bone's pose matrix, then
    the shape's translation, XYZ rotation and scale, times the bone's rest
    length with Scale to Bone Length), octahedra for the rest. The pose
    matrices come in with one `foreach_get("matrix")` (stored column by
    column) and every line is transformed in one numpy pass (0.4-0.7 ms for
    a Rigify human's 212 controls / 5,300 lines). Which bones show and
    their shapes' local lines (`Layout`, 2-4 ms) are only rebuilt when a
    check of the hide flags and collection visibility a few times a second
    sees them change, or on a press.
  - IK/FK switches ([limbs.py](vr_sculpt/limbs.py)) are found from the
    rig's drivers, not bone names: bones with two Copy Transforms whose
    second one's influence is driven by one custom property, the IK side
    being the one inside IK constraints' chains (Rigify's ORG bones,
    `IK_FK`, which drives `influence = 1 - IK_FK` through a Generator
    modifier). The IK handle is the topmost of the visible bones the IK
    target hangs from; a hidden bone placed by an IK of its own is passed
    by following that IK's target (Rigify's rear paw: the heel rides an IK
    aimed under foot_ik). Snapping to IK puts the chain's root control and
    pole on the limb's pose, puts the handle where it sits on the limb's
    end in the rest pose and moves it by the end's error (exact at once
    when the end rides it rigidly), does the same for the controls riding
    between them, then fits the bend plane with a secant search on one
    angle (the pole about shoulder-to-end, or the twist of the root
    control, or of its first visible parent). Every fit keeps the closest
    placement it found. Each step re-evaluates the rig (about 4 ms on a
    Rigify human). A custom property set from Python doesn't tag
    the depsgraph, so the drivers only see the switch after
    `obj.update_tag()`.
  - The inactive side is drawn by `limbs.StandIn`, worked out per frame
    from the limb's bones (no rig evaluation): FK controls get their limb
    bone's matrix (what the snap writes); IK ones the snap's first guess
    (chain root and toe on the limb, the pole off the elbow, the handle
    where it sits on the limb's end at rest, the controls riding it moved
    with it). Their matrices replace the bones' own in `Geometry` before
    the numpy pass, so drawing and picking agree. Whether a limb is fully on
    one side comes from the evaluated influence of its driven constraint.
  - Curl bones are found from the drivers: a `SINGLE_PROP` variable on
    `pose.bones["X"].scale.y` (Rigify's finger master drives each joint's
    `MCH-*_drv` by `(1 - sy) * pi`) or a Transform Channel on its Y / average
    scale. The pull is the change in the grabbed point's distance from the
    head (a swing keeps it, so only pulling counts), in bone lengths; the
    scale is keyed with location and Mirror X copies it.
  - Turning the controller (`Follow._step`) works per update: the hand-held
    point's move about the head (aim), then the controller's twist about the
    grab, then its swing beyond the aim, by `1 - aim / swing` (all of it
    when turning in place, none when the arm swings the wrist along), faded
    by `(0.25 m / reach)^2` past 25 cm. The controller's orientation goes
    through a 0.1 degree backlash first, so jitter never accumulates.
  - A bone's own Copy Rotation / Copy Transforms in Local Space, mixed
    Before or After Original (Rigify's tail segments), adds a turn
    `basis_for` doesn't know about. `constraint_offset` measures it at the
    grab (evaluated local rotation against the basis) and `_uncopy` takes it
    out of each write; it's constant while the copied bone doesn't move.
  - A bone drawn on another bone it moves (`custom_shape_transform`:
    Rigify's tail master on tweak_tail.002) is turned by `pose.Drive`: the
    drawn point's Jacobian over the bone's free axes is measured at the grab
    (one rig evaluation per axis, about 12 ms each on a production rig; axes
    that don't move the point are dropped, so a tail copying only X isn't
    turned about Y / Z), then each headset frame takes a damped Gauss-Newton
    step from where the last evaluation put the point and refines the
    Jacobian (Broyden, from steps over 0.002 rad). A frame whose evaluation
    hasn't caught up yet is skipped. If the drawn bone just rides the bone
    rigidly, it's an ordinary swing.
- **Puppeteering** ([puppet.py](vr_sculpt/puppet.py)): a binding is a
  `Follow` that never lets go, driven by a grip pose or the headset from the
  app timer. A take is keyed from a `frame_change_post` handler (playback
  has just applied the action for the new frame; the bindings are put back
  on top, then keyed) and from the timer, once per frame. Playback wrapping
  around ends the take; the handler only marks it, and the timer stops
  playback, since changing frames or playback from inside a frame change
  handler isn't safe.
- **Rig mode** ([rig.py](vr_sculpt/rig.py)): the Bones tool keeps the rig in
  Edit Mode (switching costs well under a millisecond) and writes edit bones
  directly: a joint is a bone's tail, or the head of a bone that isn't
  connected to its parent. What the chain carries on from (the anchor) is
  kept as names and a point in the rig's space, never as an `EditBone`,
  which a mode switch or an undo frees. Mirror X names pairs `Bone.NNN.L` /
  `.R` with both names free, so `bpy.utils.flip_name` finds a bone's
  counterpart. Bind is `object.parent_set(type='ARMATURE_AUTO')` with the
  mesh and rig in the override (any Armature modifier it had for the rig is
  removed first, as parent_set adds its own). Weights are painted by our own
  numpy brush, not `paint.weight_paint` (which, like texture paint, would
  need the desktop view aimed at every dab, and make every dab an undo
  step). Vertex groups aren't mesh attributes in 5.4, so a group is read
  once per mesh and bone into a numpy array (about 30 ms for 30k vertices)
  that the brush keeps current, and only the vertices whose weight changed
  are written, one `VertexGroup.add` each (under a microsecond apiece; a
  weight brought to 0 leaves the group). Positions come from the evaluated
  mesh at the press, so you paint the posed mesh, with brushes.py's hash grid
  and edge adjacency (Smooth). The heat map is drawn by us (Blender's weight
  overlay isn't drawn in VR): its positions and triangles are read in the
  app timer when the pose or the mesh changes, and the colored batch is
  rebuilt (at most 30 times a second) when the weights change. It lies on
  the mesh, so its small shader pulls each vertex toward the eye by 0.1% of
  its distance (same pixel, a little nearer, whatever the clip range);
  without that it z-fought with the mesh's own faces. B's undo
  keeps each stroke's previous weights per vertex.
- **Physics mode** ([physics.py](vr_sculpt/physics.py)): objects are made rigid
  with `rigidbody.object_add` / `object_remove` (an override, no area) and
  cloth (Soft too) and colliders with their modifiers, so it's Blender's
  own simulation. The simulation steps as the timeline plays, so Simulate
  plays every frame (Sync: Play Every Frame). A grabbed rigid body is made
  kinematic (Animated) and its world matrix set from the hand; Bullet keeps
  the velocity of a kinematic body when it turns dynamic again, which is the
  throw, and its own transform is put back so the next run starts the same.
  The hand colliders are passive animated rigid bodies with a Collision
  modifier ("VR Hand Collider L / R" in a "VR Physics" collection), moved to
  the tips by the app timer; their spheres are real-size meshes (a rigid
  body's shape is made once, so it can't come from the object's scale), and
  they stay shown as unselectable wire spheres: a hidden object isn't
  evaluated, so its shape comes out empty when the run is rebuilt. Push /
  Pull sets the strength of a hidden force field at each hand. Spring bones
  are our own: each one's tail is a point mass on a damped spring (0.5-8 Hz
  by stiffness, critical damping at 1) toward where its pose puts it, stepped
  at 240 Hz in real time by the app timer, kept at the bone's length, pushed
  out of the hand spheres, and turned into the bone's basis with
  `Bone.convert_local_to_pose` (parents first, as in Pose mode). What the
  bone was posed at (its base) is told apart from what we wrote last, so
  keys, Pose mode and the desktop pose it underneath; a settled spring isn't
  written, so it costs the rig no evaluation. Springs are found through the
  bones' stored settings (`bl_system_properties_get`): reading
  `PoseBone.vr_spring` would give every bone it's asked of saved settings.
  Bake reads the pose on every frame first, then simulates, then keys, so
  its own keys don't feed back into the pose it reads.
- **Paint mode** ([paint.py](vr_sculpt/paint.py)): `paint.image_paint`
  projects each dab along the 3D view, so for every dab the largest desktop
  3D view is pointed at the dab (from along the surface normal for Contact,
  from the controller for Spray), a one-element stroke is painted at the
  region center, and the view is put back right away (about 1.5-2 ms per
  dab). The brush radius is converted from hand space to pixels with that
  view's projection. The previous dab is passed as a lead-in so Smear knows
  the direction. Each call is its own undo step in Blender, so the add-on
  snapshots the image when a stroke starts; B restores it. **Pick** looks
  for the nearest surface with a color among all visible solid meshes
  (bounding boxes first) and the reference pictures, plus, for the main
  hand, the pinned picture. On the mesh being painted it reads the paint
  slot. On others it goes back from the material's Base Color to the first
  Image Texture (through its UV Map node), Color Attribute, Attribute or RGB
  node, else the socket's color. With no material it reads the active color
  attribute. Pixels are nearest-sample, with see-through parts of pictures
  skipped (alpha < 0.1). Colors come out scene linear, like the brush's. The
  preview ring reads cached pixels (the last few images, plus the paint
  image as of its last VR stroke); a press reads the image again.
- **Floating desktop window** ([desktop.py](vr_sculpt/desktop.py),
  [winput.py](vr_sculpt/winput.py)): on Windows, a worker thread copies the
  window with GDI (`BitBlt` of the window DC, about 5 ms for 1920x1017,
  menus and tooltips included) at up to 30 fps, splits it into 64-row
  strips and only converts the strips that changed; the VR draw callback
  turns those into textures. Blender ignores posted window messages (it
  reads the real cursor), so input uses `SendInput` and really moves the
  mouse; a button is only pressed when `WindowFromPoint` says Blender's
  window is the one under that point, so nothing behind or over it gets
  clicked. Keys go to the foreground window, so the keyboard first makes
  Blender the active window. Elsewhere (view only), Python
  can't read the window's final image, but every region draws into its own
  buffer and a `POST_PIXEL` draw callback runs right after, on every editor
  type. There the region's pixels are read (`read_color`, about 0.5-2 ms per
  UI region, at most 4 times a second per region) into a texture, and the
  headset draws all of them at their window positions. Regions only redraw
  when something changes, so the captures stay current between redraws. 3D
  views are the exception: their callback only sees the overlay layer, so
  they are re-rendered offscreen from the same view at half resolution.
- **Camera preview** ([camera.py](vr_sculpt/camera.py)):
  `GPUOffScreen.draw_view3d` from the scene camera, which needs a 3D view's
  draw callback: it renders while the largest desktop 3D view redraws (a
  timer asks for 20 redraws a second while a preview is shown), and only the
  headset displays it.
- **Look dev** ([lookdev.py](vr_sculpt/lookdev.py)): lights are Blender's
  light objects. A light is placed with the controller's rotation (aim poses
  and lights both point down -Z); a grab is a `DragGate` (the grab
  threshold) and then the tip plus the offset it was grabbed at, turned like
  the controller; the left hand's is Model mode's `MoveObject` without
  surface snapping. The values the page shows come from the selected light
  or from the settings for new lights, and editing a light writes both. The
  gizmos are drawn from `draw.py` with `gpu` every frame from the scene's
  lights (nothing cached, so undo can't leave them stale). The look is
  `window_manager.xr_session_settings.shading`, a `View3DShading` of its own
  that the headset uses. Its `studio_light` is one dynamic enum that means
  the studio light, the matcap or the HDRI by the shading type and light,
  so choosing one switches the type for that moment and back. Previews are
  read with the OpenImageIO module bundled with Blender (no image
  datablock): a matcap is its diffuse plus specular layer, cut to its disc;
  an HDRI is drawn as a mirror ball by reflecting the view off a sphere into
  the equirectangular image (tone mapped); a studio light is a gray ball lit
  by its four solid lights. 64 px, 2-15 ms each, worked out for a page when
  it opens and uploaded as textures two a frame. Use as world builds
  Texture Coordinate (Generated) > Mapping (rotation Z) > Environment
  Texture > Background, which matches Material Preview exactly (see below).
  The Material page finds the Principled BSDF that feeds the output, copies
  a shared material first and writes `diffuse_color` / `metallic` /
  `roughness` along with the shader inputs.
- **Navigation** ([navigation.py](vr_sculpt/navigation.py)): the stock fly
  actions keep their bindings but run `vrsculpt.navigate`, which moves
  `XrSessionState.navigation_location` / `navigation_rotation` itself, so
  Walk / Fly is read live instead of being baked into the action map. Walk
  casts a ray down from the headset and follows changes in the surface
  height (the VR tracking origin isn't the real floor, so it keeps your
  height rather than putting you on the surface). The stock `nav_grab` (the
  grips) runs `vrsculpt.grab`: Blender's `wm.xr_navigation_grab` never
  turns the view in practice, whatever its lock options say. One operator
  polls both grips; it works in tracking space against the navigation and
  hand poses from when the set of held grips last changed, and skips a step
  when the poses haven't been re-read since its last move (they'd still
  carry the old navigation).
- **Tracking objects** ([tracking.py](vr_sculpt/tracking.py)): an app timer
  ([live.py](vr_sculpt/live.py)) sets the empties' matrices from the session
  state at 90 Hz and reads the input values with `action_state_get`; custom
  property changes are followed by `update_tag()` so drivers re-run.
- **Undo.** Every trigger action that changed something (a stroke, a grab,
  a panel press, a measurement, a pose) is one step in Blender's own undo
  history: the trigger operator is an undo operator. B's quick undos in Draw
  mode (a regular undo step that deletes the last stroke) and Paint mode (the
  add-on's own per-stroke image history, which a Blender undo or redo
  resets) work on top of it. A puppet take is one step, as are the panel
  presses around it. Undo, redo and loading a file replace Blender's data
  with new copies, so anything a held trigger action kept from before (the
  scene's settings, objects, meshes, F-curves) would point at freed memory:
  `undo_pre` / `undo_post` / `redo_*` / `load_post` handlers count those
  swaps, and a trigger operator that sees the count change lets go at once
  without touching what it kept (a held desktop mouse button is still
  released). The handlers also clear the caches that hold Blender data.
- **Drawing in the headset** ([draw.py](vr_sculpt/draw.py),
  [hud.py](vr_sculpt/hud.py)): `SpaceView3D` draw handlers on region type
  `'XR'` (headset) and `'WINDOW'` (desktop). The session's
  `show_custom_overlays` is turned on at session start. Text is drawn in 3D
  with `blf` under a `gpu.matrix` transform; brush icons come from the brush
  asset previews.

### What we learned about physics from Python (5.4.0 Alpha)

Found with [tests/probe_physics.py](tests/probe_physics.py):

- `rigidbody.object_add` works from a timer with an override of the object
  and scene (it makes the rigid body world if there's none). Removing an
  object from the world's collection doesn't remove its rigid body; the
  operator does.
- The original object's `matrix_world` follows the simulation (its own
  location doesn't), so touching and grabbing see bodies where they are.
- A body made kinematic, moved frame by frame and made dynamic again keeps
  the velocity it was moved at.
- A kinematic body moved between frames pushes the others, and a played run
  with different input is simulated again rather than read back from the
  cache.
- A force field made with `object.forcefield_toggle` acts on rigid bodies but
  not on cloth until its object is linked into the scene after the field is
  made (the link rebuilds the relations). A hidden field still acts.
- Cloth and soft body output is in object space; a soft body needs the start
  frame evaluated before it steps.
- The Soft Body modifier is too slow for this, and leaks: a 642 vertex ball
  resting on a 20 cm thick table took 260 ms a frame (140 with everything
  else in the test scene running, which took 5 ms) and in most runs sank
  through it; through a 4 cm one it always did. The same ball as a cloth
  with internal springs takes 2 ms a frame, stays on the table, and dropped
  25 cm squashes to 70% of its height and springs back, so Soft is that.
  The internal springs set how soft it is; `pressure_factor` made no
  measurable difference next to them.
- Things resting on a Mesh collision shape jitter and slide; the default
  convex hull is steady.
- `ptcache.bake_from_cache` keeps a played run (an override with the
  `point_cache`); `rigidbody.bake_to_keyframes` needs a window.
- A new cloth has none of the presets' values (shear stiffness 5, Cotton has 15).

### What we learned about asset previews (5.4.0 Alpha)

Found with [tests/probe_asset_previews.py](tests/probe_asset_previews.py)
(the kit now reads previews from the linked IDs in its worker, but this is
the way to get one without linking anything):

- `bpy.utils.previews.new().load(name, "lib.blend/Object/Name", 'BLEND')`
  returns that ID's own preview, read from the file without appending or
  linking anything (`/` or `\` both work; `Collection/Name` too). Loading
  the bare .blend path gives the file's thumbnail instead (empty here).
- `bpy.data.libraries.load(path, assets_only=True)` lists names only.
  Linking gives `asset_data` (catalog id, tags) and the preview, and
  `bpy.data.temp_data()` lets that happen in a separate Main, so the open
  file never sees it.
- Appending with `reuse_local_id=True` makes a new object that shares the
  mesh appended before, but a new collection every time.
- Appended IDs keep their asset data unless `clear_asset_data=True`.
- An object that only a collection instance shows is never evaluated: its
  `matrix_world` can be stale, so instance bounds use its own transforms.
- `gpu.init()` makes `gpu` work in `--background`, so tests and the starter
  kit's build can render previews.

### What we learned about look dev (5.4.0 Alpha)

Found with [tests/probe_lookdev.py](tests/probe_lookdev.py),
[tests/probe_lookdev_world.py](tests/probe_lookdev_world.py),
[tests/probe_sculpt_lighting.py](tests/probe_sculpt_lighting.py),
[tests/sculpt_light_preview.py](tests/sculpt_light_preview.py) and
[tests/lines_preview.py](tests/lines_preview.py):

- A line board can't be made of lights in practice. EEVEE lights take no texture,
  so it takes one thin area light per line (about 0.5 ms each), and their
  reflections only read on a near-mirror material (roughness about 0.05; faint at
  0.2, gone at 0.5), only where the board reflects. Stripes from the reflection
  vector work on any material, on the whole surface, at no extra cost, and show a
  dent of 0.2% of the radius. Flat faces can't show them: each is one tone.
- `ViewLayer.material_override` applies in the viewport in Sculpt Mode, dyntopo
  included, and can be set and cleared in the middle of a session. An Attribute node
  of type Object reads an object's custom property under it, so one override can
  tell objects apart.

- **`GPUOffScreen.draw_view3d` is an image render, the XR draw isn't.** The XR
  draw passes `is_image_render=false`, so EEVEE renders one sample per redraw
  and draws the sculpt live. `draw_view3d` passes `true`, so it renders every one
  of `scene.eevee.taa_samples` in the call, and in a dyntopo session draws the mesh
  from before the session: strokes don't show. So check sculpts in the real
  viewport. Through `draw_view3d` with `taa_samples` at 1 (two eyes of 1800 x 1900,
  41k-163k vertices, RTX 4070 SUPER, Vulkan): Solid 12-15 ms, Material with a
  light and shadow 12-14 ms, without the shadow 9-10 ms. In the real viewport
  (917 x 445, 163k vertices, dyntopo, moving each frame): Solid 5.8 ms, a
  shadowless light 9.2 ms, the hand's lines 9.2 ms, turning 10.2 ms.
- With a head that never stops, nothing accumulates, so a light's shadow is
  dotted at its edges in the headset while a shadowless light stays clean.
- Light linking (`Object.light_linking.receiver_collection`) works on a dyntopo
  mesh, can be set and cleared in the middle of a session, and costs nothing
  measurable. The collection needn't be in the scene. Linking a mesh into it adds
  to `users_collection`, so code that copies those links must not see it (the hand
  light only exists in Sculpt mode).
- `object.shade_smooth`'s poll fails in Sculpt Mode, even with an override.

- The VR view has its own shading, `XrSessionSettings.shading` (a whole
  `View3DShading`), saved with the file. It starts Solid / Studio with
  Color by Material, and Material Preview starts without scene lights and
  without the scene's world (`use_scene_lights` / `use_scene_world` off;
  Rendered has both on). `show_object_extras` is off, so the headset draws
  no light objects at all.
- `studio_light` is one dynamic enum whose meaning follows the type and the
  light: the studio light (Solid, Studio), the matcap (Solid, Matcap) or the
  HDRI (Material Preview and Rendered share one). Each is kept on its own, so
  setting a matcap needs Solid / Matcap at that moment, an HDRI needs
  Material Preview or Rendered. Its `enum_items` lists only `DEFAULT` from
  Python; `preferences.studio_lights` (with `type` and `path`) is the list.
  A wrong name's error lists the valid ones.
- A World of Texture Coordinate (Generated) > Mapping (Point, rotation Z) >
  Environment Texture > Background matches Material Preview with the same
  HDRI to within rounding (mean difference 0.0003 on a mirror ball) when the
  Mapping's rotation equals `studiolight_rotate_z` and the Background's
  strength equals `studiolight_intensity`. No offset, no sign flip.
- The bundled matcaps are multilayer EXRs (`diffuse.RGBA`, `specular.RGBA`).
  `bpy.data.images.load` gives them a size of 0 x 0 and no pixels;
  OpenImageIO (bundled: `import OpenImageIO`) reads every layer, and HDRIs
  too, in a few milliseconds without making a datablock (the first file of a
  session takes ~0.25 s). The bundled HDRIs are 1024 x 512 and reach
  thousands in their brightest pixels.
- New lights (`bpy.data.lights.new`) are 10 W (a sun 10 W/m^2) with a radius
  of 0, `normalize` on, and color temperature (`use_temperature`,
  `temperature`, 800-20000 K) off. `temperature_color` is the blackbody
  color it multiplies in, not normalized. Changing `Light.type` in place turns
  the datablock into the other class (`PointLight` to `SpotLight`).
- New materials and worlds already have a node tree (Principled BSDF /
  Background); `use_nodes` is deprecated, to go in 6.0. Principled inputs are
  named `Transmission Weight`, `Emission Color`, `Emission Strength`, `Coat
  Weight`. `Material.users` counts meshes, not objects: a material on a mesh
  two objects share has one user, so sharing is the material's users or its
  mesh's. A slot switched to `link = 'OBJECT'` starts empty.

### What we learned about `paint.image_paint` (5.4.0 Alpha)

- The dab lands where the element's `mouse` looks in the 3D view; its
  `location` isn't used for projection painting.
- The element's `size` is the brush radius in pixels; the locked scene size
  isn't used.
- `mode='INVERT'` paints with the secondary color.
- The colors come from the unified paint settings even when Unified Color is
  off.
- A material's paint-slot list is only refreshed by Texture Paint mode.
- With the experimental **3D Texture Paint** preference
  (`use_3d_texture_paint`) on, the Draw-type brushes (Hard, Soft, Airbrush,
  Erase) go to another engine: it finds each dab by the element's `location`
  in **object space** and doesn't follow its `size`, and with a world-space
  `location` it answers `FINISHED` and paints nothing. Blur and Smear aren't
  affected. Painting from the desktop works either way, since mouse strokes
  are built for it. So Paint mode turns the preference off for the length of
  each call (`paint.projection_paint`, about 1.5 microseconds) and the user
  keeps it. The tests' `--factory-startup` hides this: run a check with the
  user's preferences too when something only fails on their machine.
- The brush colors are scene linear (`UnifiedPaintSettings.color` is a
  `COLOR`, not `COLOR_GAMMA`): 0.5 paints 0.737 into an 8-bit sRGB image. So
  a color picked from a byte image is converted from sRGB first, or it
  paints back lighter.
- `Object.ray_cast` and `closest_point_on_mesh` return face indices of the
  evaluated mesh (modifiers applied): read UVs and colors from
  `obj.evaluated_get(depsgraph).data`, not `obj.data`.

### What we learned about `sculpt.brush_stroke` (5.4.0 Alpha)

Found with the probes in [tests/](tests/):

- Each stroke element's **`location` is used as the dab position**, so dabs
  land at the controller tip, including on parts hidden from the desktop
  view. It is in **object space**, not world space.
- The element's **`mouse` must still be over the mesh** in a 3D viewport, or
  the dab is silently dropped. Like Paint, each dab points the largest desktop
  3D view at the tip from along the surface normal, puts the mouse at the
  region center and puts the view back (`native.AimedView`). Before, the mouse
  was the nearest vertex in the view as it was, and every dab was lost while
  the desktop view looked elsewhere.
- The element's **`size` is ignored**. The radius comes from the unified paint
  settings, even with unified size off. With the size locked to `'SCENE'`,
  `unprojected_size` is a **diameter in object space**.
- The poll needs Sculpt Mode, an active brush and a **brush-type tool active
  in the target viewport**.
- **Directional brushes** (Clay Strips, ...) do nothing with one-element
  strokes. Each call gets a zero-pressure element at the previous tip first.
- **Drag brushes** (Grab, Snake Hook, Pose, ...) move the mesh by the mouse's
  motion between the elements on screen, unprojected at the stroke's depth
  ([tests/native_drag_probe.py](tests/native_drag_probe.py)). With the view
  along the surface normal, pulling straight out moves nothing, and a mouse
  that only grazes the mesh (a view from the side) drops the dab. Each call is
  a stroke of its own, so it grabs anew where it starts: Grab and Pull have a
  strength of 0.4, and grabbing at the tip each time left the grabbed part
  further behind every call until it stopped (4 cm of a 40 cm pull). What
  works ([tests/native_drag_probe2.py](tests/native_drag_probe2.py),
  [tests/native_brushes.py](tests/native_brushes.py)): start each call where
  the grabbed vertex is now, use an orthographic view across the motion (the
  screen motion is then exactly the drag), and put the lead mouse just inside
  the faces around the vertex (through the vertex itself it can slip past an
  open border; and no further than a fifth of the brush, with the view wide
  enough for it: on a low-poly game mesh, edges longer than the brush put a
  quarter of the way outside the view and half the dabs were dropped). A
  step close to the start normal goes as two dabs at 45
  degrees, so the view never looks at the surface edge-on. Snake Hook then
  follows the hand exactly, Grab / Pull at their strength, Elastic Grab at
  0.6 of it (its falloff), Drag Cloth at 1 / strength. With symmetry on and
  the brush across the mirror plane, Blender's Symmetry Feather (on by
  default) weakens the dab there: a strand pulled from the middle of a head
  follows about two thirds of the hand, as on the desktop.
- **A brush smaller than the mesh's edges** moves only the vertex it holds
  (Snake Hook then stretches single triangles). Low-poly meshes need a radius
  of two or three edge lengths, Elastic Grab / Elastic Snake Hook (they move a
  soft region beyond the radius), or more vertices (Dyntopo, Remesh).
- **Brushes that don't work this way**: Twist (a turn of the mouse around the
  stroke's start), Grab Silhouette, and the cloth brushes that grab or bend
  (their cloth is simulated over one stroke) do nothing; Boundary's first dab
  writes NaN positions. The scrape brushes (Scrape/Fill, Multiplane, Trim) do
  nothing with the tip 1 cm off the surface, unlike Flatten; they work with it
  touching.
- **Multires brushes crash Blender** (`do_displacement_eraser_brush`) on a mesh
  without a Multires modifier: the stroke refuses them first.
- `brush.asset_activate` switches the tool too (Paint, Mask, Face Sets have
  their own); `wm.tool_set_by_id("builtin.brush")` afterwards switches the
  brush back to the Draw tool's.
- **XR action operators get a temporary context**: don't keep `context`
  across modal events. Use `bpy.context` each time.
- Python `Event` objects have no `timer` attribute.
- **Undo**: while an operator with `'UNDO'` in `bl_options` runs, operators
  it calls push no undo steps, and neither do `bpy.ops` calls made without
  `undo=True`. A dab then has no step of its own, but with dyntopo it is
  still written to the dyntopo log. An undo step pushed after such dabs
  (the trigger operator's own) doesn't match the log, and undoing it crashes
  Blender (`BM_log_undo`). Without dyntopo it undoes nothing. So each dab is
  `sculpt.brush_stroke('EXEC_DEFAULT', True, ...)`, one undo step per dab,
  and the trigger operator isn't `'UNDO'`: it pushes its own step for
  everything but native strokes (`tests/undo_preview.py`). Pushing only every
  fifth dab doesn't group them: it crashes the same way.

### What we learned about dynamic topology (5.4.0 Alpha)

Found with [tests/probe_dyntopo.py](tests/probe_dyntopo.py) and
[tests/native_dyntopo.py](tests/native_dyntopo.py):

- `sculpt.dynamic_topology_toggle` runs without its warning popup when called
  from Python, also in the background. `sculpt.detail_flood_fill` **crashes
  Blender with no window**, so Fill only runs with the desktop view override.
- `Object.use_dynamic_topology_sculpting` is only true in Sculpt Mode, but the
  mesh remembers it: entering Sculpt Mode again turns dyntopo back on.
- While dyntopo sculpts, **`obj.data` isn't written** (nor the evaluated mesh
  or the scene statistics) until Sculpt Mode ends. A Sculpt / Object / Sculpt
  round trip writes it back, but costs ~45 ms at 41k vertices. So a native
  stroke's snapshot of the mesh can be far behind the surface. When the tip has
  no snapshot vertex in reach, the stroke dabs anyway with the mouse on the
  nearest one, and Blender sculpts whatever is around `location`. Haptics still
  follow the snapshot.
- What dyntopo does to mesh data (the result is all triangles):

  | Data | Result |
  |---|---|
  | Point domain: colors, vertex group weights, mask, other attributes | interpolated onto new vertices |
  | Edge crease, bevel weight, sharp, seam | kept, and both halves of a split edge keep it |
  | Face sets, material index | kept |
  | **Face corner: UV maps, corner colors, other corner attributes** | **reset** (UVs to 0, colors to white); rest.py restores them |
  | **Shape keys** | resized but scrambled (most vertices lose their offset); rest.py keeps them for sessions started from VR. Blender also leaks a few bytes per session with shape keys |
  | Multires | the toggle turns on anyway; VR Sculpt refuses it |

- **Undoing back into an earlier dyntopo session loses every attribute**
  (stock Blender too, without the add-on: dyntopo turned off and on, or
  Sculpt Mode left and entered, then undone into the dabs before; the add-on
  side is in `tests/undo_preview.py`). Blender
  rebuilds that session's mesh from its dyntopo log, which keeps positions
  but no UV maps, material indices, point attributes or rest positions: every
  face ends up on the first material slot. Undoing back past the first
  session's start is fine (the mesh from before comes back whole). rest.py
  repairs it from its source mesh when the session ends (below).

### What we learned about UV operators (5.4.0 Alpha)

Found with [tests/probe_uv.py](tests/probe_uv.py):

- Seams are `MeshEdge.use_seam`, stored as an edge attribute `uv_seam`, which
  only exists once a seam has been set. Go through the attribute: on 274k edges
  `attributes["uv_seam"].data.foreach_get` takes 0.01 ms and
  `edges.foreach_get("use_seam")` 27 ms (setting: 0.04 ms against 32 ms).
  Pins are a corner attribute `.pn.<UV map name>`; `MeshUVLoopLayer.pin` is
  empty until it exists.
- `uv.unwrap` (methods `ANGLE_BASED`, `CONFORMAL`, `MINIMUM_STRETCH`),
  `smart_project`, `pack_islands`, `average_islands_scale` and
  `seams_from_islands` all run from a script in Edit Mode, also in the
  background, with a `temp_override` of the object.
- `uv.unwrap` only solves the selected faces. **Without pins, a partial
  unwrap repacks the patch** somewhere else in the UV square; with its border
  corners pinned, the border and everything outside stay exactly where they
  were and the inside is solved against them.
- A partial unwrap costs about as much as unwrapping the whole mesh (1000
  faces of a 131k-face mesh: ~600 ms; the whole mesh: ~630 ms; plus ~50 ms
  for the Edit Mode round trip), hence the temporary mesh for Fix.
- Unwrapping a closed mesh with no seams fails with only a warning
  ("Unwrap failed to solve") and `{'FINISHED'}`, and the probe's timing run
  on a 500k-face sphere with no seams hadn't finished after 15 minutes. VR
  Sculpt doesn't run it then and says why.
- `uv.minimize_stretch` with pins still moved UVs outside the selection a
  little, so Fix doesn't use it.
- `uv.pack_islands` turns islands by default (`rotate=True`, any angle), which
  would undo a Twist. It scales them all alike, so an island's share against
  the others survives a pack: Size relies on that.

### What we learned about controller models over OpenXR (5.4.0 Alpha, SteamVR 2.18)

Found with [tests/probe_xr_models.py](tests/probe_xr_models.py) and
[tests/probe_xr_inblender.py](tests/probe_xr_inblender.py), Quest over Steam Link:

- Blender asks for `XR_MSFT_controller_model` and nothing else for models,
  and Python gets no OpenXR handles. Neither SteamVR nor Meta's PC runtime
  has `XR_MSFT_controller_model` or `XR_FB_render_model`. SteamVR has the
  Khronos pair, `XR_EXT_render_model` + `XR_EXT_interaction_render_model`
  (with `XR_EXT_uuid`), and `XR_MND_headless`; Meta's runtime has none.
- Python can make its own instance: load the runtime DLL named by the active
  runtime's manifest and call `xrNegotiateLoaderRuntimeInterface` (Blender
  links the loader statically, so there's no loader DLL to use). SteamVR
  refuses API 1.1 from it (`XR_ERROR_API_VERSION_UNSUPPORTED`) and accepts 1.0.
- A headless session with an aim pose action bound for Touch reaches
  FOCUSED and lists the interaction render models. SteamVR's glTF is a node
  per part (body, button_x / y / a / b, button_enter, button_grip,
  thumbstick, trigger), all sharing one 2048 px PNG, no animation, no glTF
  extensions; Steam Link reports the controllers as Quest 2's.
- With the controllers down, Steam Link tracks hands and serves its
  "shuttlecock" placeholder (one body node) instead.
- **It can't run beside Blender's VR session.** A second process becomes
  the scene app: SteamVR sends Blender a quit and its session ends. A
  second instance in Blender's own process fails with
  `XR_ERROR_LIMIT_REACHED` (Blender's session carries on). So the models
  are fetched before a session and cached.

## Performance

Measured on the test machine.

| Mesh | Python engine, per frame | Native engine, per dab |
|---|---|---|
| 41k verts | ~0.2 ms math, ~5 ms with viewport redraw | ~0.5 ms |
| 164k verts | ~0.5 ms math, ~8 ms with viewport redraw | — |
| 655k verts | ~1.3 ms math (background, no redraw) | — |

For the Python engine, the limit is Blender rebuilding the whole mesh for
display after each update. The native engine only updates the touched part.

## Tests

Background (no window):

```bash
blender --background --factory-startup --python tests/test_brushes.py
```

```bash
blender --background --factory-startup --python tests/test_modal.py
```

```bash
blender --background --factory-startup --python tests/test_model.py
```

```bash
blender --background --factory-startup --python tests/test_generic.py
```

```bash
blender --background --factory-startup --python tests/test_draw.py
```

```bash
blender --background --factory-startup --python tests/test_tools.py
```

```bash
blender --background --factory-startup --python tests/test_lookdev.py
```

```bash
blender --background --factory-startup --python tests/test_smoothing.py
```

```bash
blender --background --factory-startup --python tests/test_refs.py
```

```bash
blender --background --factory-startup --python tests/test_gizmo.py
```

```bash
blender --background --factory-startup --python tests/test_paint.py
```

```bash
blender --background --factory-startup --python tests/test_anim.py
```

```bash
blender --background --factory-startup --python tests/test_pose.py
```

```bash
blender --background --factory-startup --python tests/test_ik_limits.py
```

```bash
blender --background --factory-startup --python tests/test_hard_surface.py
```

```bash
blender --background --factory-startup --python tests/test_rig.py
```

```bash
blender --background --factory-startup --python tests/test_kit.py
```

```bash
blender --background --factory-startup --python tests/test_physics.py
```

```bash
blender --background --factory-startup --python tests/test_rest.py
```

```bash
blender --background --factory-startup --python tests/test_uv.py
```

```bash
blender --background --factory-startup --python tests/test_retopo.py
```

`test_kit.py` registers a temporary asset library and points My Kit at a
temporary folder, so neither your preferences nor your kit are touched.
Rebuild the starter kit (`vr_sculpt/assets/kit`) with:

```bash
blender --background --factory-startup --python tests/make_starter_kit.py
```

`test_generic.py` enables Extra Mesh Objects for its own run (factory
settings, so your preferences aren't touched) and checks all 42 entries.

Windowed (opens Blender briefly, writes `tests/*_result.txt`):
`native_engine.py`, `native_modal.py`, `native_transform.py`,
`native_dyntopo.py` (grows a bump past the stale mesh snapshot),
`native_brushes.py` (every brush of the panel's list changes the mesh, its
mask, face sets or colors; the drag brushes follow the tip out of a ball,
across it, along a limb and up an open sheet; the list, a pick and the B
cycle on the panel; it ends with a `RESULT:` line). `brushes_preview.py`
renders the native brush buttons and the brush list (`brushes_preview.png`).
The
`overlay_preview.py`, `panel_preview.py`, `hud_preview.py` and
`tools_preview.py` scripts render the overlay to PNG, and `dyntopo_preview.py`
the Sculpt page's dyntopo rows (`dyntopo_panels.png`); `probe_capture.py`
checks region capture and offscreen camera rendering. `anim_preview.py`
checks motion paths, key dragging, onion ghosts on a rig and playback.
`undo_preview.py` runs real undos while a tape measure and a pose grab are
held (that crashed Blender before the undo guard), and undoes a native
dyntopo stroke dab by dab (that crashed Blender before each dab had its step).
`hard_surface_preview.py` builds a beveled plate with a drilled hole, a
slot, a union boss and a radial ring of bolts, and renders it with the VR
overlay, the Model panel's pages and the Mark tool's edge highlights
(`probe_hard_surface*.py` measured the
boolean solvers and how the finish stack shades). `stack_preview.py` draws
the Stack page: the list, and the settings of a bevel, a Subdivision and
the shading's group inputs.
`physics_preview.py` sets up a body, a pinned curtain, a soft blob and a
spring bone, draws the Physics pages (`physics_panels*.png`) and the scene
with Hands on and a pull held (`physics_scene.png`).
`rig_preview.py` builds a spine and mirrored arms with simulated presses
(from a timer, no area), draws the Rig pages (`rig_panels*.png`), the Bones
tool's overlay with the rubber band (`rig_bones.png`) and the heat map after
binding and painting (`rig_weights.png`).
`pose_preview.py` enters Pose Mode the way VR does (no area), records a
puppet take while the timeline really plays, and draws the Pose page and
bones (`probe_pose.py` checked the pose API).
`rigify_preview.py` generates a Rigify human and draws its bones as the
headset does, with Blender's own bone overlay off: the controls as their
widgets, one hovered, one selected (`rigify_preview.png`).
`kit_preview.py` draws the Kit sheet (`kit_panels.png`) and a box dressed
with dropped, stamped and cut starter parts (`kit_scene.png`).
`uv_preview.py` draws the UV page and a seamed sphere with the checker,
stretch and island views, the island under a tip and a Twist stroke's preview
(`uv_preview_checker.png`, `_stretch`, `_islands`, `_hover`, `_twist`).
`retopo_preview.py` lays mirrored strips, a center-line strip and an open
quad on a subdivided Suzanne and draws the Retopo pages
(`retopo_panels.png`) and the headset drawing (`retopo_scene.png`).
`lookdev_preview.py` draws the Light page, the Look sheet with its matcap
and HDRI tiles and the Material page (`lookdev_panels*.png`), and lights
with their gizmos around the sculpt ball in Material Preview
(`lookdev_scene.png`).
`gp_refs_preview.py` draws Draw with Pencil and smoothing, the Refs page and
tiles, Settings and Pose's take smoothing (`gp_refs_panels.png`), and
reference pictures, a pinned one and Pencil strokes as the headset shows
them (`gp_refs_scene.png`); `probe_pencil.py` checked the Grease Pencil API.
`gizmo_preview.py` draws the gizmo row in Model, Light and Refs
(`gizmo_panels.png`), a box's gizmo with the tip on its X arrow
(`gizmo_scene.png`) and a turn handle held mid-turn (`gizmo_drag.png`).
`paint_preview.py`
paints real Contact and Spray strokes with simulated controllers and checks
color, size, undo and picking (`probe_texpaint*.py` found how).
Run the overlay one with `test_scene.blend` loaded; create that file with
`tests/make_test_scene.py`.

## Status and limits

- Prototype. Only tested on Blender 5.4.0 Alpha with Meta Quest controllers.
- Native sculpting makes one undo step per dab (Blender's dyntopo needs
  them; see "What we learned about `sculpt.brush_stroke`"), so Ctrl+Z takes
  back one dab and a stroke can be dozens of steps. Blender keeps 32 by
  default: raise **Undo Steps** (Preferences > System) to undo whole strokes.
- Undoing into a dyntopo session before a Show texture / Auto refresh (or a
  dyntopo off / on) brings back a mesh Blender rebuilt without attributes;
  rest.py gives them back when the session ends, matched by position, so
  near the strokes undone since the refresh they can be a little off.
- UVs through dyntopo: a session dyntopo starts on its own from the desktop
  (Sculpt Mode entered there) gets its corners back only if the mesh already
  has rest positions from an earlier VR session, and its shape keys aren't
  kept (Blender has turned dyntopo on before anything can take them off).
  Custom normals aren't restored. Geometry added in Edit Mode between
  sessions sits at its rest positions, which can be degenerate (an extrude):
  start the next session from VR, which takes fresh ones.
- Retopo mode: Mirror X expects a symmetric reference (twins go to the exact
  mirrored positions, not onto the surface again). Work on one side: a strip
  that crosses the center line at an angle overlaps its mirror image (one
  along it, or starting on it, is fine), and a vertex slid onto the center
  line isn't merged with its twin. Quads are flat and the surface curved, so
  a quad much bigger than the surface's curvature sinks into it (the drawing
  lifts it 3 mm at 1 m). There are no edge loop tools yet (insert, slide,
  select), Relax pulls convex borders in a little, and the open quad ends
  when the mesh changes under it. Sculpting the reference on the desktop
  while in Retopo rebuilds the surface tree after each stroke (about 50 ms
  per 100k faces); the surface is the evaluated mesh, modifiers included.
- Creation is aligned to the world axes. Only Cube and Cylinder (our own
  versions) size non-uniformly to the drag box; other primitives keep their
  proportions. Surface snapping works when you grab, not while you drag out
  a new primitive.
- Hard surface: the Manifold solver needs closed meshes (an open cutter, like
  a plane, gets Exact, which is about 2.5x slower). Apply bakes the cut into
  the mesh, so the object stops being an editable primitive. Edge marks on a
  primitive survive resizing it, but not changing its segments or
  subdivisions (different edges). Edges a cut creates can't be marked
  themselves (they don't exist in the mesh); mark the cutter's edges, or
  let the Auto angle decide. The bevel follows its own 30 degree limit, not
  the hard / soft marks. Bevel width is in world units when you set it; it
  scales with the object after that. Slice (cut and keep the piece) isn't
  there yet. The Stack page shows a modifier's own values, in object units
  (the Finish and Shape sliders are in world units), and only number,
  toggle and choice settings: pick objects, vertex groups and curves on the
  desktop. Applying to a mesh other objects share gives the object its own
  copy first. Adding new modifier types from VR isn't there yet.
- UV page: it works on the selected object in Model mode, so to fix UVs
  after sculpting, switch to Model (that leaves Sculpt Mode). Live unwrap
  and Unwrap redo the whole mesh, about 0.6 s at 131k faces, and they lay
  the islands out again (hand-moved islands move, and Twist and Size are
  lost). Only the active UV map is used. Moving and stitching islands by hand
  is a desktop job. Under a modifier that changes the faces, Twist and Size find
  the island by the nearest face of the object's own mesh, and their preview
  shows on that mesh. Seams and UVs survive a primitive's settings changing
  only while its edges stay the same (a resize, not more segments).
- Geometry-node asset primitives in Add > Mesh aren't listed yet.
- Kit parts: only mesh objects and collections are parts (no curves,
  geometry-node assets or materials). A collection part can't be a cutter.
  Remote (online) asset libraries are listed only as far as they're already
  downloaded. Stamping doesn't follow Snap Rotation, and stamps don't stamp
  onto each other (the surfaces are the ones there when the sweep starts).
  Assets without a stored preview show an icon. A library of thousands of
  files is listed in part (the first 2000).
- Look dev: Rendered in the headset renders with the scene's engine, which
  must be EEVEE or Workbench (the Look sheet names it). Cycles and other
  external engines are blocked: for them Blender starts a new render session
  per eye on every XR draw and never frees it, and runs out of memory within
  moments (`std::bad_alloc`, 252 live Cycles sessions in the crash log). The
  panel shows "No Cycles render" instead of the Render button, and a file
  saved in Rendered, or an engine changed during a session, falls back to
  Material Preview. Use the desktop for Cycles. Light gizmos show
  only with the Light tool on; lights are picked within 3 cm of their
  center, so a big area light is grabbed at its middle. The Light page edits
  power, size, color, temperature, shadow and spot blend; a light's type,
  an area's shape and the rest are set on the desktop. New lights are placed
  in the scene collection. HDRI and matcap choices are Blender's studio
  lights (bundled plus any added in Preferences); your own HDRI files need a
  World made on the desktop. Use as world replaces the scene's world (the
  old one is kept with a fake user) and copies the HDRI's settings once;
  re-press it after changing them, unless the view shows the scene's world,
  where the sliders edit it. The Material page edits the first material's
  Principled BSDF only (other shaders show a New material button); textures,
  normal maps and the other slots are a desktop job.
- Using the desktop window from VR needs Windows; elsewhere it's view only,
  without menus and popups (they are temporary regions). It moves your real
  mouse while you point at it. The Blender window must be on screen and not
  minimized; clicks where another window covers it are refused (the title
  bar says so). The virtual keyboard sends US-layout key codes (letters,
  digits, a few symbols). The camera preview needs a visible desktop 3D view.
- Passthrough is Blender's own `show_passthrough`; whether it shows depends
  on the OpenXR runtime.
- Onion ghosts on heavy rigs cost one scene evaluation per ghost each time
  the frame or keys change (they wait while you pose live or puppeteer),
  and dragging motion path keys only moves object location keys; bone path
  markers are view only.
- Posing writes the bones' own transforms: constraints on the rig (its own
  IK, Copy Rotation, ...) still apply on top, so posing a constrained bone
  can look like it fights back. Pick the controls a rig is meant to be
  animated with. Only Limit constraints in Local Space at full influence
  are kept while solving (other spaces and other constraints still act
  afterwards). IK limits are measured as Blender's IK does it (twist about
  the bone, swing as X / Z), and IK stretch and stiffness are ignored.
  Mirror X needs .L/.R names with mirrored rest poses (as Symmetrize makes).
  Bindings last until Unbind or the end of the VR session. Takes key every
  frame (dense keys); smoothing assumes one key per frame.
- Pencil strokes: Edit doesn't reshape them, the layer's own transform is
  ignored when drawing (identity unless set on the desktop), and whether the
  headset shows Grease Pencil objects is up to Blender's VR view.
- Smoothing is one setting for every mode. With a lot of Amount or Lag, a
  stroke ends a little short of where the tip let go.
- Gizmo: on objects only (not bones, vertices or Physics bodies); handles
  are around the origin, so an object whose origin is far from its mesh has
  its gizmo there; no plane handles (two axes at once).
- Refs: pictures from a folder are listed when it changes or every few
  seconds; a picture is one image empty (no movie or sequence references).
- Rig mode: bones are made with roll 0 (fix rolls on the desktop if a
  rig needs them) and all deform. Bind runs Blender's bone heat while you
  wait, which can take seconds on a heavy mesh, and it fails silently on
  bones outside the mesh (they're named in the header). The heat map and the
  brush's copy of the weights are read when you press or switch bones, so
  weights changed on the desktop show after the next press. Mirror X for
  weights mirrors across the mesh's own X; for bones, across the rig's.
  Weights paints only bound meshes (Bind first).
- Physics mode: cloth and soft things don't push rigid bodies (Blender's
  simulations are one way), and hands can push but not grab them. Rigid
  body constraints, fluids, particles and force field objects aren't on
  the panel (set them on the desktop; they run and react the same). The
  simulation runs on Blender's main thread between headset frames, so a
  heavy one (dense cloth, many bodies, a desktop Soft Body) lowers the
  headset's frame rate, and as Simulate plays every frame it also plays in
  slow motion rather than skipping. Simulate sets the scene's playback to Play Every Frame. A run
  replays from the cache only until something changes; Keep run bakes it.
  The hand colliders show on the desktop as small wire spheres while Hands
  is on (they're removed when it's off, in another mode, or after VR).
  Spring bones are simulated in real time, not per frame, so a played
  animation's springs differ a little between runs; Bake (no hands) is the
  repeatable version, and a puppet take doesn't key them. A bone with a
  spring ignores its constraints while the spring moves it, and Pin's Top
  edge is the top as the mesh stands when you choose it.
- Paint mode needs a desktop 3D view (it paints through it) and briefly moves
  that view for each dab. In Blender's own undo history every dab is a step;
  B in VR undoes whole strokes. Clone, Fill and Mask brushes aren't on the
  hand panel (pick them on the desktop; they need extra setup).
- Controller models come from the runtime only on SteamVR (Meta's runtime
  has no model extension), only before a session, and their press motions
  are guesses from the shapes. On controllers laid out unlike Touch, the
  face button that lights may not be the one SteamVR binds
  ([docs/controller_bindings.md](docs/controller_bindings.md)).
- Hand tracking isn't possible from an add-on: Blender's VR layer doesn't
  enable OpenXR's hand tracking or hand interaction extensions, so drawing
  uses controllers.
- Blender plans to move VR out of the add-on list into core (issue #161834),
  which may change how action maps are set up.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
