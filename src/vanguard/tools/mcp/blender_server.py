#!/usr/bin/env python3
"""
V.A.N.G.U.A.R.D. Blender-MCP Server
Runs as a Model Context Protocol stdio server providing 3D CAD, modeling, export and rendering tools.
Workspace: /workspaces/cad_blender
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path
from mcp.server.mcpserver import MCPServer

WORKSPACE_DIR = Path("/workspaces/cad_blender")
WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)

server = MCPServer("vanguard-blender-mcp")

@server.tool()
def execute_blender_code(code: str, blend_file: str = "") -> str:
    """Executes Python code inside headless Blender using bpy."""
    script_path = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(code)
            script_path = f.name

        cmd = ["blender", "-b"]
        if blend_file:
            target_blend = WORKSPACE_DIR / blend_file if not os.path.isabs(blend_file) else Path(blend_file)
            if target_blend.exists():
                cmd.append(str(target_blend))

        cmd.extend(["--python", script_path])
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=str(WORKSPACE_DIR))
        return f"Output:\n{res.stdout}\nErrors:\n{res.stderr}"
    except Exception as e:
        return f"Error executing Blender code: {e}"
    finally:
        if script_path and os.path.exists(script_path):
            os.remove(script_path)

@server.tool()
def create_3d_primitive(shape: str, name: str = "Object", size: float = 2.0, blend_file: str = "scene.blend") -> str:
    """Creates a basic 3D mesh primitive (cube, sphere, cylinder, cone, plane) and saves to blend file."""
    save_path = WORKSPACE_DIR / blend_file
    code = f"""
import bpy
# Reset scene
bpy.ops.wm.read_factory_settings(use_empty=True)
shape = "{shape.lower()}"
if shape == "cube":
    bpy.ops.mesh.primitive_cube_add(size={size})
elif shape == "sphere":
    bpy.ops.mesh.primitive_uv_sphere_add(radius={size/2.0})
elif shape == "cylinder":
    bpy.ops.mesh.primitive_cylinder_add(radius={size/2.0}, depth={size})
elif shape == "cone":
    bpy.ops.mesh.primitive_cone_add(radius1={size/2.0}, depth={size})
else:
    bpy.ops.mesh.primitive_plane_add(size={size})

obj = bpy.context.active_object
obj.name = "{name}"
bpy.ops.wm.save_as_mainfile(filepath="{str(save_path)}")
print("Saved mesh primitive '{shape}' to {str(save_path)}")
"""
    return execute_blender_code(code)

@server.tool()
def export_3d_scene(blend_file: str = "scene.blend", format: str = "stl", output_file: str = "model.stl") -> str:
    """Exports the 3D scene from blend file to stl, obj, or gltf for 3D printing or visualization."""
    target_blend = WORKSPACE_DIR / blend_file
    out_path = WORKSPACE_DIR / output_file
    fmt = format.lower()

    export_cmd = ""
    if fmt == "stl":
        export_cmd = f"bpy.ops.wm.stl_export(filepath='{str(out_path)}')"
    elif fmt == "obj":
        export_cmd = f"bpy.ops.wm.obj_export(filepath='{str(out_path)}')"
    elif fmt in ["gltf", "glb"]:
        export_cmd = f"bpy.ops.export_scene.gltf(filepath='{str(out_path)}')"
    else:
        return f"Unsupported format '{format}'. Use stl, obj, or gltf."

    code = f"""
import bpy
bpy.ops.wm.open_mainfile(filepath="{str(target_blend)}")
{export_cmd}
print("Successfully exported scene to {str(out_path)}")
"""
    return execute_blender_code(code)

@server.tool()
def render_3d_view(blend_file: str = "scene.blend", output_image: str = "render.png") -> str:
    """Renders the scene camera view to a PNG image in /workspaces/cad_blender."""
    target_blend = WORKSPACE_DIR / blend_file
    out_img = WORKSPACE_DIR / output_image
    code = f"""
import bpy
bpy.ops.wm.open_mainfile(filepath="{str(target_blend)}")
bpy.context.scene.render.filepath = "{str(out_img)}"
bpy.context.scene.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print("Rendered view to {str(out_img)}")
"""
    return execute_blender_code(code)

if __name__ == "__main__":
    import asyncio
    asyncio.run(server.run_stdio_async())
