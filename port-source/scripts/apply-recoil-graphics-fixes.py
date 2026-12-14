"""Apply the verified macOS shader-validation fix and experimental ground-plate fallback.

Targets the commit-pinned Recoil source checkout in external/recoil. Fails closed if
upstream source differs from the expected anchors. Safe to run repeatedly.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECOIL = ROOT / "external" / "recoil"


def replace_once(source, old, new, label):
    # The replacement contains the old GLSL gl_Position/main anchor, so check
    # for the new block *first* to make this operation idempotent.
    if new in source:
        if source.count(new) != 1:
            raise RuntimeError(f"{label}: patched block occurs more than once")
        return source
    if source.count(old) != 1:
        raise RuntimeError(
            f"{label}: expected exactly one original anchor; found {source.count(old)}"
        )
    return source.replace(old, new, 1)


def patch_edits():
    files = {
        "rts/Rendering/Shaders/Shader.cpp": [],
        "cont/base/springcontent/shaders/GLSL/GroundDecalsVertProg.glsl": [],
        "cont/base/springcontent/shaders/GLSL/GroundDecalsFragProg.glsl": [],
    }

    # A freshly linked GLSL program initially places all samplers on unit 0.
    # Restore saved uniforms/samplers before program validation.
    files["rts/Rendering/Shaders/Shader.cpp"].append((
        """\t\t// FIXME: fails on ATI, see https://springrts.com/mantis/view.php?id=4715
\t\tif (validate && (!globalRendering->haveAMD && !globalRendering->haveIntel))
\t\t\tValidate();

\t\t// copy full program state from old to new program (uniforms etc.)
\t\tif (IsValid())
\t\t\tGLSLCopyState(objID, oldValid ? oldProgID : 0, &uniformStates);""",
        """\t\t// Restore sampler assignments before validating the linked program.
\t\t// Newly linked samplers default to texture unit 0.
\t\tif (IsValid())
\t\t\tGLSLCopyState(objID, oldValid ? oldProgID : 0, &uniformStates);

\t\t// FIXME: fails on ATI, see https://springrts.com/mantis/view.php?id=4715
\t\tif (validate && (!globalRendering->haveAMD && !globalRendering->haveIntel))
\t\t\tValidate();""",
        "GLSL relink sampler validation",
    ))

    vert = "cont/base/springcontent/shaders/GLSL/GroundDecalsVertProg.glsl"
    frag = "cont/base/springcontent/shaders/GLSL/GroundDecalsFragProg.glsl"

    files[vert].append((
        "     out vec4 vData1;",
        "out vec2 directPlateUV; // experimental direct ground-plate fallback\n     out vec4 vData1;",
        "vertex varying",
    ))
    files[vert].append((
        "\tgl_Position = gl_ModelViewProjectionMatrix * vec4(worldPos, 1.0);",
        """\t// macOS fallback: draw ground plates as two terrain-height-sampled
\t// triangles instead of depth-projected proxy boxes. Other decal types
\t// retain the original path. This is intentionally experimental.
\tif (vDecalType == 1.0) {
\t\tif (gl_VertexID >= 6) {
\t\t\tgl_Position = vec4(2.0, 2.0, 2.0, 1.0);
\t\t\tdirectPlateUV = vec2(0.0);
\t\t\treturn;
\t\t}

\t\t// Counterclockwise top-facing triangles: BL-TR-TL, BL-BR-TR.
\t\tint cornerIndex[6] = int[6](1, 3, 2, 1, 4, 3);
\t\tvec2 cornerUV[6] = vec2[6](
\t\t\tvec2(0.0, 1.0),
\t\t\tvec2(1.0, 0.0),
\t\t\tvec2(0.0, 0.0),
\t\t\tvec2(0.0, 1.0),
\t\t\tvec2(1.0, 1.0),
\t\t\tvec2(1.0, 0.0)
\t\t);

\t\tvec3 platePos = vTranformedPos[cornerIndex[gl_VertexID]].xyz;
\t\tplatePos.y = HeightAtWorldPos(platePos.xz) + 1.5;
\t\tdirectPlateUV = cornerUV[gl_VertexID];
\t\tgl_Position = gl_ModelViewProjectionMatrix * vec4(platePos, 1.0);
\t\treturn;
\t}

\tgl_Position = gl_ModelViewProjectionMatrix * vec4(worldPos, 1.0);""",
        "direct ground-plate vertex geometry",
    ))
    files[frag].append((
        "     in vec4 vData1;",
        "in vec2 directPlateUV; // experimental direct ground-plate fallback\n     in vec4 vData1;",
        "fragment varying",
    ))
    files[frag].append((
        "vec3 worldPos = GetFragmentWorldPos();",
        """// macOS fallback: sample existing building ground-plate textures
\t// directly, bypassing the unreliable depth-based projection.
\t// Other decal types continue through the original fragment shader.
\tif (vDecalType == 1.0) {
\t\tvec2 atlasUV = vec2(
\t\t\tmix(vuvMain.x, vuvMain.z, directPlateUV.x),
\t\t\tmix(vuvMain.y, vuvMain.w, directPlateUV.y)
\t\t);
\t\t#ifdef USE_TEXTURE_ARRAY
\t\t\tvec4 plateColor = texture(
\t\t\t\tatlasTex,
\t\t\t\tvec3(fract(atlasUV.x), atlasUV.y, floor(vuvMain.x))
\t\t\t);
\t\t#else
\t\t\tvec4 plateColor = texture(atlasTex, atlasUV);
\t\t#endif
\t\tfragColor = plateColor * (2.0 * vTintColor);
\t\tfragColor.a *= clamp(vAlpha, 0.0, 1.0);
\t\treturn;
\t}

\tvec3 worldPos = GetFragmentWorldPos();""",
        "direct ground-plate fragment shading",
    ))

    return files


def patched_text(source, edits, relative_path):
    for old, new, label in edits:
        source = replace_once(source, old, new, f"{relative_path}: {label}")
    return source


def main():
    files = patch_edits()
    # Check all expected anchors before writing any source files.
    updates = {}
    for relative_path, edits in files.items():
        path = RECOIL / relative_path
        source = path.read_text()
        updates[path] = patched_text(source, edits, relative_path)

    for path, patched in updates.items():
        if path.read_text() != patched:
            path.write_text(patched)
            print(f"Applied graphics fix: {path.relative_to(RECOIL)}")
        else:
            print(f"Already patched: {path.relative_to(RECOIL)}")


if __name__ == "__main__":
    main()
