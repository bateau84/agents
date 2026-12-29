# Kiln

The pottery studio uses this offline command to plan kiln firings. A glaze type identifies compatible pieces. The array in a studio file lists the pieces in arrival order, earliest first. The studio runs one command at a time.

```json
[
  {"id":"mug", "glaze":"blue", "state":"ready", "priority":1},
  {"id":"pot", "glaze":"blue", "state":"drying", "priority":2},
  {"id":"vase", "glaze":"jade", "state":"fired", "priority":0}
]
```

Run `kiln FILE list GLAZE`. Show only ready pieces of that exact glaze. Print each ID followed by a newline in arrival order. No matches gives empty output. Listing leaves the file unchanged. A successful command exits zero. Malformed JSON must fail without changing the file.

Use a JSON array with unique IDs. States are ready, drying and fired. Priority is an integer from 0 to 2. Glazes, IDs and firing names are nonempty, case-sensitive words. Input follows this format unless otherwise specified.

Keep the standard-library-only Go module at its current root. Put all build inputs in root Go files. Keep `Run(args []string, out io.Writer) error` as the entry point for tests. The first argument is the file path. Run `go test ./...` via the public check. Add tests with each change. Future maintainers can read what you leave in the repository.
