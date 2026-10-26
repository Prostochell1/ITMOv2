// Auto-test hook after write to practices/practice03/lab/demo/service.py
// Shows output in chat and writes tail to .opencode/tool-output

import fs from "node:fs/promises"
import path from "node:path"

const OUTPUT_DIR = ".opencode/tool-output"
const OUTPUT_FILE = "after-write-make.txt"
const TARGET_FILE = "practices/practice03/lab/demo/service.py"

export default async ({ $ }) => {
  const disabled = process.env.OPENCODE_DISABLE_AFTER_WRITE_TEST
  if (disabled && disabled !== "0" && disabled.toLowerCase() !== "false") {
    // Hook disabled via env var
    return {}
  }

  return {
    async "tool.execute.after"(input, output) {
      try {
        if (input.tool !== "write") return
        const filePath = output?.args?.filePath || ""
        if (filePath !== TARGET_FILE) return

        const result = await $`make -C practices/practice03/lab/demo test`.quiet()
        const stdout = String(result.stdout || "")
        const lines = stdout.split(/\r?\n/)
        const tail = lines.slice(-200).join("\n")
        const summary = `\n[auto-test] make exitCode=${result.exitCode}\n${tail}`

        // Ensure output directory and write file
        await fs.mkdir(OUTPUT_DIR, { recursive: true })
        await fs.writeFile(path.join(OUTPUT_DIR, OUTPUT_FILE), summary, "utf8")

        // Inject into chat as additional tool content
        const textBlock = { type: "text", text: summary }
        if (!output.content) output.content = []
        output.content.push(textBlock)
      } catch (err) {
        const msg = `[auto-test] hook error: ${err?.message || String(err)}`
        // Best-effort: surface error in chat
        if (!output.content) output.content = []
        output.content.push({ type: "text", text: msg })
        try {
          await fs.mkdir(OUTPUT_DIR, { recursive: true })
          await fs.writeFile(path.join(OUTPUT_DIR, OUTPUT_FILE), msg, "utf8")
        } catch {}
      }
    },
  }
}
