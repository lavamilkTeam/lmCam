# EDA CLI-only policy

This repository follows the user's latest tool-channel decision.

- Use `/home/dev/.local/bin/easyeda` for EasyEDA project operations.
- Use `/home/dev/.local/bin/kicad-cli` for KiCad checks and exports when the project is KiCad.
- Use the locally installed Freerouting CLI only on an exported copy, then import the result through a CLI-supported path.
- Do not call EasyEDA Agent MCP, KiCad MCP, or any other MCP for project writes or checks.
- Every imported or generated result must be reloaded or reopened through CLI, checked again, and recorded with the exact command.

The repository's PCB design rules remain in force, including 45-degree routing, 3W spacing, continuous return paths, hand-solder clearance, and disclosure of checks that were not actually run.
