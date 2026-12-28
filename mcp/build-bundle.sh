#!/bin/bash
# Build the MCPB bundle for the MCP Registry release.
# Usage: bash mcp/build-bundle.sh [output.mcpb]
# Run from the repository root. Requires Node.js 18+ (npx fetches the mcpb CLI).
set -euo pipefail

OUT="${1:-cn-math-taxonomy-mcp.mcpb}"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

mkdir -p "$STAGE/mcp" "$STAGE/data/questions"
cp mcp/manifest.json "$STAGE/manifest.json"
cp mcp/server.mjs "$STAGE/mcp/server.mjs"
cp mcp/README.md "$STAGE/README.md"
cp data/topics.json data/dependencies.json "$STAGE/data/"
cp data/questions/*.json "$STAGE/data/questions/"

npx -y @anthropic-ai/mcpb@2.1.2 validate "$STAGE/manifest.json"
npx -y @anthropic-ai/mcpb@2.1.2 pack "$STAGE" "$OUT"
ls -lh "$OUT"
