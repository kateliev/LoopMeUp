# encoding: utf-8
"""Runs INSIDE FontLab 9 (Scripting panel or MCP run_python): the active LoopMeUp Circuit Tile
-> font/build/<family>/*.otf. FontLab expands the live strokes on export; the
source stays live. Then run `python font/finish.py` outside FontLab."""
import os
import fontlab as fl

ws = fl.flWorkspace.instance()
package = ws.currentPackage
assert package.path.endswith('LoopMeUp-Circuit-Tile.vfj'), 'Make LoopMeUp-Circuit-Tile.vfj the active font first.'
control = fl.ExportControl()
control.profileName = 'OpenType PS'
control.destinationMode = 2     # into destinationFolder
control.destinationFolder = os.path.join(os.path.dirname(os.path.dirname(package.path)), 'build')
control.conflictMode = 1        # replace
ws.exportFont(package, control)
print(control.destinationFolder)
