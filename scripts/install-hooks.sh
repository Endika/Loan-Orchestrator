#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
HOOKS_DIR="$PROJECT_ROOT/.git/hooks"
SOURCE_HOOK="$SCRIPT_DIR/hooks/pre-commit"
TARGET_HOOK="$HOOKS_DIR/pre-commit"

if [ ! -d "$PROJECT_ROOT/.git" ]; then
    echo "❌ Error: Not a git repository. Please initialize git first with 'git init'"
    exit 1
fi

mkdir -p "$HOOKS_DIR"

if [ ! -f "$SOURCE_HOOK" ]; then
    echo "❌ Error: Source hook not found at $SOURCE_HOOK"
    exit 1
fi

echo "📋 Installing pre-commit hook..."
cp "$SOURCE_HOOK" "$TARGET_HOOK"

chmod +x "$TARGET_HOOK"

echo "✅ Pre-commit hook installed successfully!"
echo ""
echo "The hook will now run before each commit:"
echo "  - Backend checks (lint, type-check, test)"
echo "  - Frontend tests"
echo ""
echo "To skip the hook for a single commit, use: git commit --no-verify"

