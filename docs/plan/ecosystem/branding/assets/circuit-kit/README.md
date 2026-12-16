# EA Agentic visual identity

Use the cloud loop for EA Agentic and the open C for Agentic Company. The three nodes represent agents coordinating through one hub. Keep the two identities distinct. The cloud is a scalable redraw of the supplied artwork. The existing profile banner retains the original raster artwork. The six sibling marks are working designs.

## Choose a file

Use the 512 × 512 [organization avatar](avatar/organization.png) for the account. The white margin fits a circular crop. Repository cards are separate 1280 × 640 PNGs. The organization card belongs to the .github repository.

| Repository | Vector | Transparent PNG | Social preview |
| --- | --- | --- | --- |
| .github | [SVG](marks/organization.svg) | [1024 px](marks/organization.png) | [Card](social/organization.png) |
| company | [SVG](marks/company.svg) | [1024 px](marks/company.png) | [Card](social/company.png) |
| platform | [SVG](marks/platform.svg) | [1024 px](marks/platform.png) | [Card](social/platform.png) |
| company-bootstrap | [SVG](marks/company-bootstrap.svg) | [1024 px](marks/company-bootstrap.png) | [Card](social/company-bootstrap.png) |
| gateway | [SVG](marks/gateway.svg) | [1024 px](marks/gateway.png) | [Card](social/gateway.png) |
| security-fabric | [SVG](marks/security-fabric.svg) | [1024 px](marks/security-fabric.png) | [Card](social/security-fabric.png) |
| context-engine | [SVG](marks/context-engine.svg) | [1024 px](marks/context-engine.png) | [Card](social/context-engine.png) |
| model-engine | [SVG](marks/model-engine.svg) | [1024 px](marks/model-engine.png) | [Card](social/model-engine.png) |

## Layout and typography

- Use Inter with Arial and sans-serif fallbacks. For a 1280 px card, set the title at 67–79 px semibold, the two-line description at 39 px regular and the status at 25 px bold. Keep at least 64 px around text.
- Use white (#FFFFFF) for cards, navy (#10243F) for headings, slate (#254660) for copy and deep teal (#006583) for labels. Reserve cyan (#04E2DE) through blue (#0057A3) to navy (#00356A) for artwork. Use a white tile on dark surfaces if the edge disappears.
- Keep the square viewBox. Leave at least one eighth of the symbol width clear on each side. Prefer 40 px or more for detailed marks. Check the silhouette at 16 and 32 px for browser tabs.
- Keep rounded traces and circular terminals inside broad ribbons. Avoid extra particles, texture, shadows and decorative networks. Use the same mark throughout a product. State the product name in adjacent text or alternative text.
- Preserve the local alpha, proposal and archive labels until project status changes. Describe proposed architecture as a design. Do not depict unverified integrations.

## Maintenance

Edit the SVG next to each PNG. Export with Inter installed. For example, run `inkscape social/company.svg -w 1280 -o social/company.png`. Keep the Company mark identical in the kit, the documentation and the web public directory. The web shell and favicon share a single file.

Before publishing, check the eight cards at reduced width, the avatar in a circle and marks against light and dark backgrounds. Reopen each repository's social preview settings after saving. Track settings changes separately from commits.
