# CLI Surface: github-advanced-search-mcp

**Status:** Bootstrapped (Cycle 005.0)
**Execution Method:** Docker Run (Image: `github-search-api:latest`)

## Invocation Template

```bash
docker run --rm \
  -e GITHUB_TOKEN="${GITHUB_TOKEN}" \
  --entrypoint /usr/local/bin/gh-search-server \
  github-search-api:latest \
  <COMMAND> [ARGS]
```

## Commands

### `query` - search execution
```bash
gh-search-server query [OPTIONS] <QUERY>
```

**Arguments:**
- `<QUERY>`: The search query string (e.g. "sysdig filter user:toxicwind")

**Options:**
- `-t, --category <CATEGORIES>`: `repo`, `code`, `issue`, `user` (repeatable)
- `-l, --limit <LIMIT>`: Results per category (default: 10)
- ` --smart`: Enable smart connected-file discovery
- ` --human`: Human-readable output (default: JSON)
- ` --raw`: Skip custom scoring/ranking

## Examples

**1. Basic Code Search (JSON)**
```bash
docker run --rm -e GITHUB_TOKEN="$GITHUB_TOKEN" --entrypoint /usr/local/bin/gh-search-server github-search-api:latest \
  query "process-substitution language:bash" -t code
```

**2. Repository Discovery (Human Readable)**
```bash
docker run --rm -e GITHUB_TOKEN="$GITHUB_TOKEN" --entrypoint /usr/local/bin/gh-search-server github-search-api:latest \
  query "gnome shell extension language:javascript" -t repo --human
```

**3. Smart Context Search**
```bash
docker run --rm -e GITHUB_TOKEN="$GITHUB_TOKEN" --entrypoint /usr/local/bin/gh-search-server github-search-api:latest \
  query "sysdig scap" --smart
```
