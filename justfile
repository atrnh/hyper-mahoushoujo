# Show available recipes
default:
    @just --list

# Regenerate all theme files from palettes.toml (pruning stale outputs)
build:
    python3 scripts/build.py

# Verify generated theme files match palettes.toml without writing
check:
    python3 scripts/build.py --check

# Run the Python validation test suite
test:
    python3 -m unittest -v scripts/test_build.py

# Validate generated files with any locally installed target tools
validate-tools:
    #!/usr/bin/env bash
    set -euo pipefail
    if command -v ghostty >/dev/null 2>&1; then
        for f in ghostty/mahoushoujo-*; do
            ghostty +validate-config --config-file="$f"
        done
        echo "ghostty: ok"
    fi
    if command -v fzf >/dev/null 2>&1; then
        for f in fzf/mahoushoujo-*.sh; do
            sh -c ". \"$f\" && printf 'alpha\nbeta\n' | fzf --filter=alpha >/dev/null"
        done
        echo "fzf: ok"
    fi
    if command -v starship >/dev/null 2>&1; then
        for f in starship/mahoushoujo-*.toml; do
            name=$(basename "$f" .toml)
            tmp=$(mktemp)
            printf 'palette = "%s"\n' "$name" > "$tmp"
            cat "$f" >> "$tmp"
            STARSHIP_CONFIG="$tmp" starship print-config >/dev/null
            rm -f "$tmp"
        done
        echo "starship: ok"
    fi
    if command -v zellij >/dev/null 2>&1; then
        for f in zellij/mahoushoujo-*.kdl; do
            name=$(basename "$f" .kdl)
            tmp=$(mktemp)
            printf 'theme "%s"\n' "$name" > "$tmp"
            cat "$f" >> "$tmp"
            zellij --config "$tmp" setup --check >/dev/null
            rm -f "$tmp"
        done
        echo "zellij: ok"
    fi

# Run sync check, unit tests, and local tool validation
verify: check test validate-tools
