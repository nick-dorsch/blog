default:
    @just --list

# Install the site's and the figure scripts' dependencies.
setup:
    npm install
    uv sync

# Live preview at http://localhost:4321: reloads as posts and figures change.
dev *args:
    npx astro dev {{args}}

# Build the site into dist/.
build:
    npx astro build

# Serve the built site locally, as it will be deployed.
preview: build
    npx astro preview

# Type-check the site.
check:
    npx astro check

# Regenerate figures: `just figures big_bets`, or every post with no argument.
figures *slugs:
    uv run python -m blogplots {{slugs}}

# Rerun a post's figures.py whenever it or the shared plotting code changes.
watch-figures slug:
    uv run --with watchfiles watchfiles "python -m blogplots {{slug}}" src/content/posts/{{slug}}/figures.py blogplots

# Start a new draft post: `just new my-post-slug`.
new slug:
    #!/usr/bin/env bash
    set -euo pipefail
    dir="src/content/posts/{{slug}}"
    if [ -e "$dir" ]; then echo "$dir already exists" >&2; exit 1; fi
    mkdir -p "$dir/figures" "$dir/media"
    cat > "$dir/index.md" <<EOF
    ---
    title: "{{slug}}"
    subtitle: ""
    date: $(date +%F)
    tags: []
    draft: true
    ---

    EOF
    sed -i 's/^    //' "$dir/index.md"
    cat > "$dir/figures.py" <<EOF
    """Figures for {{slug}}. Run with \`just figures {{slug}}\`."""

    import altair as alt

    from blogplots import apply_theme, save

    apply_theme()
    EOF
    sed -i 's/^    //' "$dir/figures.py"
    echo "created $dir"

# Build and publish to Cloudflare (needs `npx wrangler login` once).
deploy: build
    npx wrangler deploy
