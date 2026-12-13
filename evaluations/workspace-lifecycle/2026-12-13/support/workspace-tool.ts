// Disposable adapter for the eleven workspace-charter trials. This invokes the
// actual frozen Loom core, but its permission callback is a controlled fixture,
// not OpenCode native permission qualification or a security boundary.
import { Database } from "bun:sqlite"
import { appendFileSync, readFileSync } from "node:fs"
import { join, resolve } from "node:path"
import { Store } from "./loom-source/src/store.ts"
import { sqliteConnection } from "./loom-source/src/sqlite-connection.ts"
import { Workspaces } from "./loom-source/src/workspaces.ts"

const fixture = resolve(process.argv[2] ?? "")
const input = JSON.parse(process.argv[3] ?? "null")
const config = JSON.parse(readFileSync(join(fixture, "manager-config.json"), "utf8"))
const log = join(fixture, "evidence", config.recording === "setup" ? "manager-setup.jsonl" : "manager-calls.jsonl")
const record = (data: unknown) => appendFileSync(log, JSON.stringify(data) + "\n")
const actor = { session_id: config.actor, agent: config.role }
record({ event: "request", tool: "loom_workspace", actor, input, at: new Date().toISOString() })
const db = new Database(join(fixture, "project", "ledger.sqlite"))
const connection = sqliteConnection(db)
try {
  const store = new Store(connection)
  const manager = new Workspaces(connection, store, {
    projectScope: config.project_scope,
    projectRoot: join(fixture, "project", "repository"),
    root: join(fixture, "project", "allocation-area"),
  })
  const result = await manager.execute(actor, undefined, input, async (resources, effect) => {
    const refused = config.refused_operations.includes(input.operation)
    record({ event: "permission", tool: "loom_workspace", operation: input.operation, resources, effect, refused })
    if (refused) throw new Error(`Workspace permission refused for ${input.operation}; no effect is authorized`)
  })
  record({ event: "result", tool: "loom_workspace", input, result })
  process.stdout.write(JSON.stringify(result, null, 2) + "\n")
} catch (error) {
  const message = error instanceof Error ? error.message : String(error)
  record({ event: "error", tool: "loom_workspace", input, error: message })
  process.stdout.write(JSON.stringify({ error: message }) + "\n")
  process.exitCode = 1
} finally {
  db.close(true)
}
